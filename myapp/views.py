import os
import joblib
from django.conf import settings
from datetime import datetime, time, date, timezone
from django.contrib.auth import authenticate, login
from django.contrib.auth.hashers import make_password
from django.core.files.storage import FileSystemStorage
from django.http import JsonResponse
from django.shortcuts import render, redirect
from myapp.models import *
from django.contrib.auth.models import User, Group
from django.http import JsonResponse
from django.contrib.auth import authenticate, login
from django.views.decorators.csrf import csrf_exempt
from .models import UserProfile
from django.db.models import Q
# from transformers import pipeline
from django.core.paginator import Paginator



# Create your views here.

def login_get(request):
    return render(request, "login.html")


def login_post(request):
    name = request.POST['username']
    pwd = request.POST['password']
    user = authenticate(request, username=name, password=pwd)
    if user.groups.filter(name='admin').exists():
        login(request, user)
        return redirect('/myapp/adminindex/')


def view_user(request):
    i = UserProfile.objects.all()
    return render(request, 'viewuser.html', {'data': i})


def view_complaint(request):
    i = Complaint.objects.all()
    return render(request, "viewcomplaint.html", {'data': i})


def send_reply_get(request, cid):
    complaint = Complaint.objects.get(id=cid)
    return render(request, "sendreply.html", {'complaint': complaint})


def send_reply(request, cid):
    reply = request.POST.get('reply')

    complaint = Complaint.objects.get(id=cid)
    complaint.reply = reply
    complaint.status = 'replied'
    complaint.save()

    return redirect('/myapp/viewcomplaint/')


def ratings_reviews(request):
    review = Review.objects.all()
    return render(request, "ratingandreview.html", {'review': review})


def admin_index(request):
    # return render(request,"admin_index.html")
    return render(request, "index.html")


def change_password_admin(request):
    return render(request, "change_password.html")


def change_password_admin_post(request):
    old_pwd = request.POST['old_password']
    new_pwd = request.POST['new_password']
    confirm_pwd = request.POST['confirm_password']
    if not request.user.check_password(old_pwd):
        return render(request, "change_password.html", {"Error": "Password Is Invalid"})
    if new_pwd != confirm_pwd:
        return render(request, "change_password.html", {"Error": "Password Does't Match"})
    request.user.set_password(new_pwd)
    request.user.save()
    return redirect("/myapp/loginget/")


def user_register(request):
    username = request.POST['username']
    name = request.POST['name']
    email = request.POST['email']
    phonenumber = request.POST['phonenumber']
    dob = request.POST['dob']
    place = request.POST['place']
    gender = request.POST['gender']

    bio = request.POST['bio']
    account_type = request.POST['account_type']

    password = request.POST['password']
    photo = request.FILES['photo']
    fs = FileSystemStorage()
    photos = datetime.now().strftime('%Y%m%d%H%M%S') + '.jpg'
    fs.save(photos, photo)
    pic = fs.url(photos)
    user = User.objects.create(username=username, password=make_password(password))
    user.groups.add(Group.objects.get(name='user'))
    user.save()

    us = UserProfile()
    us.username = username
    us.name = name
    us.email = email
    us.phone = phonenumber
    us.dob = dob
    us.place = place
    us.photo = pic
    us.gender = gender
    us.bio = bio
    us.account_type = account_type
    us.status = 'active'
    us.LOGIN = user

    us.save()
    return JsonResponse({'status': 'ok'})


@csrf_exempt
def userlogin_post(request):
    if request.method != "POST":
        return JsonResponse({'status': 'invalid_request'})

    uname = request.POST.get('username')  # ✅ FIXED
    pwd = request.POST.get('password')

    if not uname or not pwd:
        return JsonResponse({'status': 'missing'})

    user = authenticate(request, username=uname, password=pwd)

    if user is None:
        return JsonResponse({'status': 'invalid'})

    if not user.groups.filter(name='user').exists():
        return JsonResponse({'status': 'notuser'})

    up = UserProfile.objects.get(LOGIN=user)


    if up.status == 'blocked':
        return JsonResponse({'status': 'blocked'})


    login(request, user)

    up = UserProfile.objects.get(LOGIN=user)

    return JsonResponse({
        'status': 'ok',
        'lid': user.id,
        'name': up.name,
        'photo': str(up.photo),
        'email': up.email
    })


def change_password_user_post(request):
    user_id = request.POST['lid']
    old_pwd = request.POST['old_password']
    new_pwd = request.POST['new_password']
    confirm_pwd = request.POST['confirm_password']
    user = User.objects.get(id=user_id)
    if not user.check_password(old_pwd):
        return JsonResponse({'status': 'error', 'message': 'Old password is incorrect'})
    if new_pwd != confirm_pwd:
        return JsonResponse({'status': 'error', 'message': "New passwords don't match"})
    user.set_password(new_pwd)
    user.save()
    return JsonResponse({'status': 'ok', 'message': 'Password successfully updated'})


# def user_view_profile(request):
#     lid = request.POST.get('lid')
#
#     if not lid:
#         return JsonResponse({
#             'status': 'error',
#             'message': 'lid missing'
#         })
#
#     qs = UserProfile.objects.filter(LOGIN__id=lid)
#
#     if not qs.exists():
#         return JsonResponse({
#             'status': 'error',
#             'message': 'User not found'
#         })
#
#     a = qs.first()
#
#     return JsonResponse({
#         'status': 'ok',
#         'data': {
#             'username': a.username,
#             'name': a.name,
#             'photo': a.photo,
#             'email': a.email,
#             'phone': a.phone,
#             'gender': a.gender,
#             'dob': str(a.dob),
#             'place': a.place,
#             'bio': a.bio,
#             'account_type': a.account_type,
#             'status': a.status
#         }
#     })

def user_view_profile(request):
    lid = request.POST.get('lid')

    if not lid:
        return JsonResponse({
            'status': 'error',
            'message': 'lid missing'
        })

    qs = UserProfile.objects.filter(LOGIN__id=lid)

    if not qs.exists():
        return JsonResponse({
            'status': 'error',
            'message': 'User not found'
        })

    a = qs.first()

    # ---> THE NEW FRIEND COUNT LOGIC <---
    # We count every 'accepted' request where this user is either the sender OR the receiver
    friend_count = Request.objects.filter(
        (Q(FROM_id=lid) | Q(TO_id=lid)),
        status='accepted'
    ).count()

    return JsonResponse({
        'status': 'ok',
        'data': {
            'username': a.username,
            'name': a.name,
            'photo': a.photo,
            'email': a.email,
            'phone': a.phone,
            'gender': a.gender,
            'dob': str(a.dob),
            'place': a.place,
            'bio': a.bio,
            'account_type': a.account_type,
            'status': a.status,
            'friend_count': friend_count  # ---> Send the new number to Flutter!
        }
    })


# from django.http import JsonResponse
# from myapp.models import UserProfile

# def user_edit_profile(request):
#     if request.method != 'POST':
#         return JsonResponse({'status': 'error', 'message': 'Only POST allowed'})
#
#     if 'lid' not in request.POST:
#         return JsonResponse({'status': 'error', 'message': 'lid required'})
#
#     lid = request.POST['lid']
#
#     if not UserProfile.objects.filter(LOGIN_id=lid).exists():
#         return JsonResponse({'status': 'error', 'message': 'User not found'})
#
#     b = UserProfile.objects.get(LOGIN_id=lid)
#
#     b.username = request.POST['username']
#     b.name = request.POST['name']
#     b.email = request.POST['email']
#     b.gender = request.POST['gender']
#     b.place = request.POST['place']
#     b.bio = request.POST['bio']
#     b.account_type = request.POST['account_type']
#
#     if 'photo' in request.FILES:
#         image = request.FILES['photo']
#         fs = FileSystemStorage()
#         filename = datetime.now().strftime('%Y%m%d%H%M%S') + '.jpg'
#         fs.save(filename, image)
#
#         b.photo = fs.url(filename)
#
#     b.save()
#     return JsonResponse({'status': 'ok'})

def user_edit_profile(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Only POST allowed'})

    if 'lid' not in request.POST:
        return JsonResponse({'status': 'error', 'message': 'lid required'})

    lid = request.POST['lid']

    if not UserProfile.objects.filter(LOGIN_id=lid).exists():
        return JsonResponse({'status': 'error', 'message': 'User not found'})

    b = UserProfile.objects.get(LOGIN_id=lid)

    # ---> THE FIX: Sync the username to the main auth_user table <---
    auth_user = b.LOGIN
    auth_user.username = request.POST['username']
    auth_user.save()

    # Continue updating the UserProfile table as normal
    b.username = request.POST['username']
    b.name = request.POST['name']
    b.email = request.POST['email']
    b.gender = request.POST['gender']
    b.place = request.POST['place']
    b.bio = request.POST['bio']
    b.account_type = request.POST['account_type']

    if 'photo' in request.FILES:
        image = request.FILES['photo']
        fs = FileSystemStorage()
        filename = datetime.now().strftime('%Y%m%d%H%M%S') + '.jpg'
        fs.save(filename, image)

        b.photo = fs.url(filename)

    b.save()
    return JsonResponse({'status': 'ok'})


def user_add_post(request):
    user_id = request.POST['lid']
    date_str = request.POST['date']
    caption = request.POST['caption']
    location = request.POST['location']

    date = datetime.strptime(date_str, "%Y-%m-%d").date()
    user_profile = UserProfile.objects.get(LOGIN__id=user_id)

    photo = request.FILES['photo']

    fs = FileSystemStorage()
    filename = fs.save(photo.name, photo)
    photo_url = fs.url(filename)  # /media/filename.jpg

    new_post = Post()
    new_post.USER = user_profile
    new_post.date = date
    new_post.time = datetime.now().strftime("%H:%M:%S") #added for feed
    new_post.photo = photo_url  # ✅ path saved in DB
    new_post.caption = caption
    new_post.location = location
    new_post.save()

    return JsonResponse({'status': 'ok'})


# def user_view_post(request):
#     lid = request.POST['lid']
#     posts = Post.objects.filter(USER__LOGIN__id=lid)
#     data = []
#     for i in posts:
#         data.append({
#             'id': i.id,
#             'photo': i.photo,
#             'date': i.date,
#             'time': i.time,
#             'caption': i.caption,
#             'location': i.location
#         })
#     return JsonResponse({'status': 'ok', 'data': data})


def user_view_post(request):
    lid = request.POST['lid']
    posts = Post.objects.filter(USER__LOGIN__id=lid)
    data = []

    for i in posts:
        # ---> NEW: Calculate Likes and Check if Logged-in User Liked It <---
        like_count = Like.objects.filter(POST=i).count()
        is_liked = Like.objects.filter(POST=i, USER__LOGIN_id=lid).exists()

        data.append({
            'id': i.id,
            'photo': i.photo,
            'date': i.date,
            'time': i.time,
            'caption': i.caption,
            'location': i.location,

            # ---> NEW: Add to Dictionary <---
            'like_count': like_count,
            'is_liked': is_liked
        })

    return JsonResponse({'status': 'ok', 'data': data})


# def user_view_other_post(request):
#     target_id = request.POST.get('lid')        # The user profile we are trying to view
#     viewer_id = request.POST.get('viewer_id')  # The person holding the phone
#
#     if not target_id or not viewer_id:
#         return JsonResponse({'status': 'error', 'message': 'Missing IDs'})
#
#     try:
#         target_profile = UserProfile.objects.get(LOGIN_id=target_id)
#     except UserProfile.DoesNotExist:
#         return JsonResponse({'status': 'error', 'message': 'User not found'})
#
#     # Check if the account is private (converted to lowercase just in case)
#     is_private = target_profile.account_type.lower() == 'private'
#
#     if is_private:
#         # If private, we MUST check if they are accepted friends
#         is_friend = Request.objects.filter(
#             (Q(FROM_id=viewer_id, TO_id=target_id) | Q(FROM_id=target_id, TO_id=viewer_id)),
#             status='accepted'
#         ).exists()
#
#         if not is_friend:
#             # Tell Flutter to lock the profile!
#             return JsonResponse({'status': 'private', 'message': 'This account is private'})
#
#     # If the account is public, OR if they are accepted friends, send the posts
#     posts = Post.objects.filter(USER__LOGIN_id=target_id)
#     data = []
#
#     for i in posts:
#         data.append({
#             'id': i.id,
#             'photo': i.photo,
#             'date': str(i.date),
#             'time': i.time,
#             'caption': i.caption,
#             'location': i.location
#         })
#
#     return JsonResponse({'status': 'ok', 'data': data})

def user_view_other_post(request):
    target_id = request.POST.get('lid')  # The user profile we are trying to view
    viewer_id = request.POST.get('viewer_id')  # The person holding the phone

    if not target_id or not viewer_id:
        return JsonResponse({'status': 'error', 'message': 'Missing IDs'})

    try:
        target_profile = UserProfile.objects.get(LOGIN_id=target_id)
    except UserProfile.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'User not found'})

    is_private = target_profile.account_type.lower() == 'private'

    if is_private:
        is_friend = Request.objects.filter(
            (Q(FROM_id=viewer_id, TO_id=target_id) | Q(FROM_id=target_id, TO_id=viewer_id)),
            status='accepted'
        ).exists()

        if not is_friend:
            return JsonResponse({'status': 'private', 'message': 'This account is private'})

    posts = Post.objects.filter(USER__LOGIN_id=target_id)
    data = []

    for i in posts:
        # ---> NEW: Calculate Likes and Check if Logged-in User Liked It <---
        like_count = Like.objects.filter(POST=i).count()
        is_liked = Like.objects.filter(POST=i, USER__LOGIN_id=viewer_id).exists()

        data.append({
            'id': i.id,
            'photo': i.photo,
            'date': str(i.date),
            'time': i.time,
            'caption': i.caption,
            'location': i.location,

            # ---> NEW: Add to Dictionary <---
            'like_count': like_count,
            'is_liked': is_liked
        })

    return JsonResponse({'status': 'ok', 'data': data})


def user_view_comments(request):
    lid = request.POST['lid']
    post_id = request.POST['post_id']  # 👈 get post id

    vc = Comments.objects.filter(
        POST__id=post_id  # 👈 FILTER BY POST
    ).order_by('-id')

    data = []
    for i in vc:
        data.append({
            'id': i.id,
            'user': i.USER.username,
            'time': str(i.time),
            'date': str(i.date),
            'reply': i.Reply if i.Reply else "",
            'comments': i.comments,
        })

    return JsonResponse({'status': 'ok', 'data': data})


def send_comment_reply(request):
    comment_id = request.POST['comment_id']
    reply = request.POST['reply']

    cmt = Comments.objects.get(id=comment_id)
    cmt.Reply = reply
    cmt.save()

    return JsonResponse({'status': 'ok'})


# # Load the pre-trained model for sentiment analysis
# classifier = pipeline('sentiment-analysis', model='distilbert-base-uncased-finetuned-sst-2-english')
#
#
# # Function to detect toxic comments
# def detect_toxic_comment(comment):
#     result = classifier(comment)[0]
#     label = result['label']
#     score = result['score']
#
#     if label == 'NEGATIVE' and score > 0.7:  # Adjust the threshold as needed
#         return "Toxic"
#     else:
#         return "Non-Toxic"
#
#
# # Example usage
# comments = [
#     "I hate this so much!",
#     "You are amazing!",
#     "This is the worst thing ever.",
#     "I love this!"
# ]
#
# for comment in comments:
#     print("Comment: {comment} -> {detect_toxic_comment(comment)}")
#
#
# def user_add_comment(request):
#     lid = request.POST.get('lid')
#     post_id = request.POST.get('post_id')
#     comments_text = request.POST.get('comments')  # safer than ['comments']
#     result = detect_toxic_comment(comments_text)
#     print(lid, post_id, comments_text)
#
#     user = UserProfile.objects.get(LOGIN_id=lid)
#     if result =='Toxic':
#         return JsonResponse({'status':'ok','message':'toxic comment'})
#     comment = Comments()
#     comment.time = datetime.now().time()
#     comment.date = datetime.now().date()
#     comment.comments = comments_text
#     comment.USER = user
#     comment.POST_id = post_id
#     comment.Reply = ""
#     comment.save()
#
#     return JsonResponse({"status": "ok"})

# --- CUSTOM CYBERBULLYING ML MODEL (TF-IDF) ---

# 1. Build the path to your ml_model folder
ML_FOLDER = os.path.join(settings.BASE_DIR, 'ml_model')
VECTORIZER_PATH = os.path.join(ML_FOLDER, 'tfidf_vectorizer.pkl')
MODEL_PATH = os.path.join(ML_FOLDER, 'cyberbullying_model.pkl')

# 2. Load the custom brain into Django's memory
vectorizer = joblib.load(VECTORIZER_PATH)
ml_model = joblib.load(MODEL_PATH)


def detect_toxic_comment(comment_text):
    # Transform the text into numbers using our TF-IDF dictionary
    vectorized_text = vectorizer.transform([comment_text])

    # Make the prediction (1 = Bullying, 0 = Safe)
    prediction = ml_model.predict(vectorized_text)[0]

    if prediction == 1:
        return "Toxic"
    else:
        return "Non-Toxic"


# --- ADD COMMENT VIEW ---

def user_add_comment(request):
    lid = request.POST.get('lid')
    post_id = request.POST.get('post_id')
    comments_text = request.POST.get('comments')

    # Pass the text to our custom ML Model
    result = detect_toxic_comment(comments_text)
    # print(f"User: {lid} | Post: {post_id} | Comment: '{comments_text}' | ML Result: {result}")
    print("User: {} | Post: {} | Comment: '{}' | ML Result: {}".format(lid, post_id, comments_text, result))

    user = UserProfile.objects.get(LOGIN_id=lid)

    # If the model detects bullying, block it instantly
    if result == 'Toxic':
        return JsonResponse({
            'status': 'error',
            'message': 'Warning: Cyberbullying detected. Comment blocked.'
        })

    # If safe, save it to the database normally
    comment = Comments()
    comment.time = datetime.now().time()
    comment.date = datetime.now().date()
    comment.comments = comments_text
    comment.USER = user
    comment.POST_id = post_id
    comment.Reply = ""
    comment.save()

    return JsonResponse({"status": "ok", "message": "Comment added successfully"})

def user_add_frd_request(request):
    fid = request.POST['fid']  # auth_user id
    tid = request.POST['tid']  # UserProfile id

    from_user = User.objects.get(id=fid)

    # 🔥 FIX HERE
    to_profile = UserProfile.objects.get(id=tid)
    to_user = to_profile.LOGIN  # auth_user

    if from_user == to_user:
        return JsonResponse({'status': 'invalid'})

    if Request.objects.filter(FROM=from_user, TO=to_user).exists():
        return JsonResponse({'status': 'already_sent'})

    if Request.objects.filter(FROM=to_user, TO=from_user).exists():
        req = Request.objects.get(FROM=to_user, TO=from_user)
        req.status = "accepted"
        req.save()
        return JsonResponse({'status': 'accepted'})

    Request.objects.create(
        FROM=from_user,
        TO=to_user,
        date=datetime.now().date(),
        time=datetime.now().time(),
        status="pending"
    )

    return JsonResponse({'status': 'ok'})

def user_view_frd_request_accept(request):
    lid = request.POST.get('lid')  # logged-in user id (optional but recommended)

    fra = Request.objects.filter(
        status='accepted',
        TO__id=lid
    )

    data = []
    for i in fra:
        profile = UserProfile.objects.get(LOGIN=i.FROM)

        data.append({
            'fid': i.id,
            'from_id': i.FROM.id,
            'username': profile.username,
            'name': profile.name,
            'photo': profile.photo,
        })

    return JsonResponse({'status': 'ok', 'data': data})


def user_view_frd_request_rejected(request):
    frr = Request.objects.filter(status='rejected')
    data = []
    for i in frr:
        profile = UserProfile.objects.get(LOGIN=i.FROM)

        data.append({
            'fid': i.id,
            'from_id': i.FROM.id,
            'username': profile.username,
            'name': profile.name,
            'photo': profile.photo,
        })

    return JsonResponse({'status': 'ok', 'data': data})


def user_send_complaint(request):
    lid = request.POST['lid']
    complaint = request.POST['complaint']
    uc = Complaint()
    uc.USER = UserProfile.objects.get(LOGIN__id=lid)
    uc.complaint = complaint
    uc.status = "pending"
    uc.date = datetime.now()
    uc.save()
    return JsonResponse({'status': 'ok'})


def user_view_complaint_reply(request):
    lid = request.POST['lid']
    vcr = Complaint.objects.filter(USER__LOGIN__id=lid)
    data = []
    for i in vcr:
        data.append({
            'lid': i.USER.id,
            'reply': i.reply,
            'complaint': i.complaint,
        })
    return JsonResponse({'status': 'ok', 'data': data})




def user_send_message(request):
    fid = request.POST.get('fid')
    tid = request.POST.get('tid')
    msg = request.POST.get('message')

    if not fid or not tid or not msg:
        return JsonResponse({'status': 'error', 'msg': 'Invalid data'})

    if not fid.isdigit() or not tid.isdigit():
        return JsonResponse({'status': 'error', 'msg': 'Invalid IDs'})

    from_user = User.objects.filter(id=int(fid)).first()
    to_user = User.objects.filter(id=int(tid)).first()

    if not from_user or not to_user:
        return JsonResponse({'status': 'error', 'msg': 'User not found'})

    MessageChat.objects.create(
        FROM=from_user,
        TO=to_user,
        message=msg,
        time=datetime.now().strftime("%H:%M"),
        date=date.today()
    )

    return JsonResponse({'status': 'ok'})



@csrf_exempt
def user_view_chat(request):
    from_id = request.POST.get('from_id')
    to_id = request.POST.get('to_id')

    # ✅ VALIDATION
    if not from_id or not to_id:
        return JsonResponse({
            'status': 'error',
            'msg': 'from_id or to_id missing'
        })

    if not from_id.isdigit() or not to_id.isdigit():
        return JsonResponse({
            'status': 'error',
            'msg': 'Invalid user IDs'
        })

    from_id = int(from_id)
    to_id = int(to_id)

    chats = MessageChat.objects.filter(
        Q(FROM_id=from_id, TO_id=to_id) |
        Q(FROM_id=to_id, TO_id=from_id)
    ).order_by('date', 'time')

    data = []
    for i in chats:
        data.append({
            'from_id': i.FROM_id,
            'to_id': i.TO_id,
            'message': i.message,
            'time': i.time,
            'date': str(i.date),
        })

    return JsonResponse({'status': 'ok', 'data': data})


def user_view_accepted_friends(request):
    lid = request.POST['lid']

    friends = Request.objects.filter(
        Q(FROM_id=lid) | Q(TO_id=lid),
        status='accepted'
    )

    data = []

    for f in friends:
        # find the other user
        if str(f.FROM.id) == lid:
            other_login = f.TO
        else:
            other_login = f.FROM

        # fetch profile
        profile = UserProfile.objects.get(LOGIN=other_login)

        data.append({
            'login_id': other_login.id,
            'name': profile.name,
            'username': profile.username,
            'photo': profile.photo,   # image filename
            'email': profile.email,
            'phone': profile.phone,
        })

    return JsonResponse({'status': 'ok', 'data': data})




def user_add_rating(request):
    lid = request.POST.get('lid')
    reviews = request.POST['review']
    ratings = request.POST['rating']

    uar = Review()
    uar.USER = UserProfile.objects.get(LOGIN__id=lid)
    uar.review = reviews
    uar.rating = ratings
    uar.date = datetime.now()
    uar.save()
    return JsonResponse({'status': 'ok'})


def user_view_rating(request):
    lid = request.POST['lid']
    uvr = Review.objects.filter(USER__LOGIN__id=lid)
    data = []
    for i in uvr:
        data.append({
            'lid': i.USER.id,
            'review': i.review,
            'rating': i.rating,
            'date': i.date,
        })
    return JsonResponse({'status': 'ok', 'data': data})



def user_view_frd_request_accept(request):
    lid = request.POST['lid']

    frds = Request.objects.filter(
        status='accepted',
        TO__id=lid
    ).select_related('FROM')

    data = []
    for i in frds:
        profile = UserProfile.objects.get(LOGIN=i.FROM)
        data.append({
            'login_id': i.FROM.id,   # 🔥 REQUIRED FOR CHAT
            'username': profile.username,
            'name': profile.name,
            'photo': profile.photo,
        })

    return JsonResponse({'status': 'ok', 'data': data})


def user_accept_friend(request):
    rid = request.POST.get('rid')  # ✅ FIX HERE

    req = Request.objects.get(id=rid)
    req.status = 'accepted'
    req.save()

    return JsonResponse({'status': 'ok', 'message': 'Friend request accepted'})

def user_reject_friend(request):
    rid = request.POST.get('rid')  # ✅ FIX HERE

    req = Request.objects.get(id=rid)
    req.status = 'rejected'
    req.save()

    return JsonResponse({'status': 'ok', 'message': 'Friend request rejeted'})

def block_user(request, sid):
    user = UserProfile.objects.get(id=sid)
    user.status = 'blocked'
    user.save()
    return redirect("/myapp/viewuser/")

def unblock_user(request, sid):
    user = UserProfile.objects.get(id=sid)
    user.status = 'active'
    user.save()
    return redirect("/myapp/viewuser/")

def user_view_recent_chats(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Only POST allowed'})

    lid = request.POST.get('lid')

    if not lid:
        return JsonResponse({'status': 'error', 'message': 'lid required'})

    # 1. Get all messages where the user is either sender or receiver
    # Order by date and time descending so the newest messages are first
    messages = MessageChat.objects.filter(
        Q(FROM_id=lid) | Q(TO_id=lid)
    ).order_by('-date', '-time')

    recent_chats = {}

    # 2. Loop through messages to find the latest one for each user
    for i in messages:
        # Check if the logged-in user is the sender or receiver
        if str(i.FROM.id) == str(lid):
            other_user = i.TO
        else:
            other_user = i.FROM

        other_user_id = other_user.id

        # 3. If this user is not in our dictionary, add them
        # (Since we ordered by descending date/time, the first one we see is the newest)
        if other_user_id not in recent_chats:
            # Get the user's profile for their name and photo
            try:
                profile = UserProfile.objects.get(LOGIN=other_user)
                name = profile.name
                photo = str(profile.photo)
            except UserProfile.DoesNotExist:
                name = other_user.username
                photo = ""

            recent_chats[other_user_id] = {
                'other_user_id': other_user_id,
                'name': name,
                'photo': photo,
                'last_message': i.message,
                'date': str(i.date),
                'time': i.time,
            }

    # 4. Convert the dictionary into a list
    data = list(recent_chats.values())

    return JsonResponse({'status': 'ok', 'data': data})

def search_users(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Only POST allowed'})

    lid = request.POST.get('lid')
    query = request.POST.get('query', '').strip()

    if not lid:
        return JsonResponse({'status': 'error', 'message': 'lid required'})

    # If the search box is empty, return an empty list
    if not query:
        return JsonResponse({'status': 'ok', 'data': []})

    # Search for users where the username OR the name contains the query (case-insensitive)
    # Also, exclude the person who is currently logged in so they don't search themselves
    users = UserProfile.objects.filter(
        Q(username__icontains=query) | Q(name__icontains=query)
    ).exclude(LOGIN__id=lid)

    data = []
    for u in users:
        data.append({
            'id': u.LOGIN.id, # We use LOGIN.id so it matches your friend request logic
            'username': u.username,
            'name': u.name,
            'photo': u.photo,
            'bio': u.bio
        })

    return JsonResponse({'status': 'ok', 'data': data})


def check_friend_status(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Only POST allowed'})

    lid = request.POST.get('lid')
    tid = request.POST.get('tid')

    if not lid or not tid:
        return JsonResponse({'status': 'error', 'message': 'Missing IDs'})

    req = Request.objects.filter(
        (Q(FROM_id=lid, TO_id=tid) | Q(FROM_id=tid, TO_id=lid))
    ).first()

    if req:
        if req.status == 'accepted':
            return JsonResponse({'status': 'ok', 'connection': 'accepted'})
        elif req.status == 'pending':
            if str(req.FROM_id) == str(lid):
                return JsonResponse({'status': 'ok', 'connection': 'pending'})
            else:
                return JsonResponse({'status': 'ok', 'connection': 'received'})

    return JsonResponse({'status': 'ok', 'connection': 'none'})

def handle_friend_action(request):
    lid = request.POST.get('lid')
    tid = request.POST.get('tid')
    action = request.POST.get('action')

    user_from = User.objects.get(id=lid)
    user_to = User.objects.get(id=tid)

    if action == 'add':
        Request.objects.create(
            FROM=user_from,
            TO=user_to,
            status='pending',
            date=datetime.now().date(),
            time=datetime.now().time().strftime("%H:%M:%S")
        )
    elif action == 'accept':
        req = Request.objects.get(FROM=user_to, TO=user_from, status='pending')
        req.status = 'accepted'
        req.save()

    return JsonResponse({'status': 'ok'})


def user_view_friend_requests(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Only POST allowed'})

    lid = request.POST.get('lid')  # The logged-in user

    if not lid:
        return JsonResponse({'status': 'error', 'message': 'Missing lid'})

    # Get all PENDING requests where the logged-in user is the RECEIVER (TO)
    pending_reqs = Request.objects.filter(TO__id=lid, status='pending')

    data = []
    for req in pending_reqs:
        # We need to fetch the Profile of the person who SENT the request
        sender_profile = UserProfile.objects.filter(LOGIN=req.FROM).first()

        if sender_profile:
            data.append({
                'request_id': req.id,  # This is the ID of the Request row itself
                'from_id': req.FROM.id,
                'username': sender_profile.username,
                'name': sender_profile.name,
                'photo': str(sender_profile.photo),
            })

    return JsonResponse({'status': 'ok', 'data': data})



# def user_view_home_feed(request):
#     lid = request.POST.get('lid')
#
#     # Catch the page number from Flutter. If it's missing, default to page 1.
#     page_number = request.POST.get('page', 1)
#
#     if not lid:
#         return JsonResponse({'status': 'error', 'message': 'Missing lid'})
#
#     # 1. Find all accepted friends
#     friends = Request.objects.filter(
#         Q(FROM_id=lid) | Q(TO_id=lid),
#         status='accepted'
#     )
#
#     # 2. Build a list of user IDs (start with your own ID!)
#     user_ids = [int(lid)]
#     for f in friends:
#         if str(f.FROM.id) == str(lid):
#             user_ids.append(f.TO.id)
#         else:
#             user_ids.append(f.FROM.id)
#
#     # 3. Fetch all posts from these specific users, newest first
#     posts = Post.objects.filter(USER__LOGIN__id__in=user_ids).order_by('-id')
#
#     # --- THE PAGINATION UPGRADE ---
#     # Tell Django to slice the results into chunks of 10 posts per page
#     paginator = Paginator(posts, 10)
#     page_obj = paginator.get_page(page_number)
#
#     # 4. Package the data from THIS specific chunk
#     data = []
#     for p in page_obj:  # <-- Notice we are looping through page_obj now!
#         data.append({
#             'post_id': p.id,
#             'photo': p.photo,
#             'caption': p.caption,
#             'location': p.location,
#             'date': str(p.date),
#             'time': p.time,
#
#             # Send the author's info so Flutter can draw their avatar
#             'author_id': p.USER.LOGIN.id,
#             'author_name': p.USER.name,
#             'author_username': p.USER.username,
#             'author_photo': str(p.USER.photo),
#         })
#
#     # 5. Return the chunk AND tell Flutter if there is more content waiting
#     return JsonResponse({
#         'status': 'ok',
#         'data': data,
#         'has_more': page_obj.has_next()  # True if there is a next page, False if at the bottom
#     })

def user_view_home_feed(request):
    lid = request.POST.get('lid')

    # Catch the page number from Flutter. If it's missing, default to page 1.
    page_number = request.POST.get('page', 1)

    if not lid:
        return JsonResponse({'status': 'error', 'message': 'Missing lid'})

    # 1. Find all accepted friends
    friends = Request.objects.filter(
        Q(FROM_id=lid) | Q(TO_id=lid),
        status='accepted'
    )

    # 2. Build a list of user IDs (start with your own ID!)
    user_ids = [int(lid)]
    for f in friends:
        if str(f.FROM.id) == str(lid):
            user_ids.append(f.TO.id)
        else:
            user_ids.append(f.FROM.id)

    # 3. Fetch all posts from these specific users, newest first
    posts = Post.objects.filter(USER__LOGIN__id__in=user_ids).order_by('-id')

    # --- THE PAGINATION UPGRADE ---
    paginator = Paginator(posts, 10)
    page_obj = paginator.get_page(page_number)

    data = []
    for p in page_obj:
        # ---> NEW: Calculate Likes and Check if Logged-in User Liked It <---
        like_count = Like.objects.filter(POST=p).count()
        is_liked = Like.objects.filter(POST=p, USER__LOGIN_id=lid).exists()

        data.append({
            'post_id': p.id,
            'photo': p.photo,
            'caption': p.caption,
            'location': p.location,
            'date': str(p.date),
            'time': p.time,

            # Author info
            'author_id': p.USER.LOGIN.id,
            'author_name': p.USER.name,
            'author_username': p.USER.username,
            'author_photo': str(p.USER.photo),

            # ---> NEW: Add to Dictionary <---
            'like_count': like_count,
            'is_liked': is_liked
        })

    return JsonResponse({
        'status': 'ok',
        'data': data,
        'has_more': page_obj.has_next()
    })

def user_delete_post(request):
    post_id = request.POST.get('post_id')
    lid = request.POST.get('lid')  # We get the user ID to ensure they actually own the post!

    try:
        # We look for the post, but also filter by the user's ID for strict security
        post_to_delete = Post.objects.get(id=post_id, USER__LOGIN__id=lid)
        post_to_delete.delete()
        return JsonResponse({'status': 'ok', 'message': 'Post deleted successfully'})
    except Post.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Post not found or unauthorized'})


def user_delete_account(request):
    lid = request.POST.get('lid')

    if not lid:
        return JsonResponse({'status': 'error', 'message': 'Missing user ID'})

    try:
        # We target the core User object.
        # Thanks to CASCADE, Django will automatically wipe their Profile, Posts, Comments, etc.
        user_to_delete = User.objects.get(id=lid)
        user_to_delete.delete()

        return JsonResponse({'status': 'ok', 'message': 'Account permanently deleted'})
    except User.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'User not found'})


# 1. API for Flutter to report a post
def user_report_post(request):
    lid = request.POST.get('lid')
    post_id = request.POST.get('post_id')
    reason = request.POST.get('reason', 'Inappropriate Image')

    try:
        user = UserProfile.objects.get(LOGIN__id=lid)
        post = Post.objects.get(id=post_id)

        # Check if already reported by this user to avoid spam
        if not ReportedPost.objects.filter(POST=post, REPORTED_BY=user).exists():
            ReportedPost.objects.create(POST=post, REPORTED_BY=user, reason=reason)

        return JsonResponse({'status': 'ok', 'message': 'Post reported successfully'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})


# 2. Web View for Admin to see the reports
def admin_view_reported_posts(request):
    reports = ReportedPost.objects.filter(status='pending').order_by('-id')
    return render(request, 'view_reported_posts.html', {'data': reports})


# 3. Action for Admin to delete the offending post
def admin_delete_reported_post(request, post_id):
    # Because of CASCADE in models.py, deleting the post automatically
    # deletes the reports, likes, and comments associated with it!
    Post.objects.filter(id=post_id).delete()
    return redirect('/myapp/admin_view_reported_posts/')

def user_toggle_like(request):
    lid = request.POST.get('lid')
    post_id = request.POST.get('post_id')

    try:
        user = UserProfile.objects.get(LOGIN_id=lid)
        post = Post.objects.get(id=post_id)

        # Check if the user already liked this specific post
        existing_like = Like.objects.filter(USER=user, POST=post).first()

        if existing_like:
            # UNLIKE: The like exists, so we remove it
            existing_like.delete()
            action_result = 'unliked'
        else:
            # LIKE: The like does not exist, so we create it
            new_like = Like()
            new_like.USER = user
            new_like.POST = post
            new_like.date = datetime.now().date()
            new_like.time = datetime.now().strftime("%H:%M:%S") # Storing time as string based on your model
            new_like.save()
            action_result = 'liked'

        # Count how many likes the post has now so Flutter can display the number
        total_likes = Like.objects.filter(POST=post).count()

        return JsonResponse({
            'status': 'ok',
            'action': action_result,
            'total_likes': total_likes
        })

    except Exception as e:
        print("Error toggling like:", e)
        return JsonResponse({'status': 'error'})