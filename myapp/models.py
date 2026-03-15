from django.db import models
from django.contrib.auth.models import User
class UserProfile(models.Model):
    LOGIN=models.OneToOneField(User,on_delete=models.CASCADE)
    username=models.CharField(max_length=100)
    name=models.CharField(max_length=100)
    photo=models.CharField(max_length=100)
    email=models.CharField(max_length=100)
    phone=models.CharField(max_length=10)
    gender=models.CharField(max_length=10)
    dob = models.DateField()
    place=models.CharField(max_length=50)
    bio=models.CharField(max_length=200)
    account_type=models.CharField(max_length=50)
    status=models.CharField(max_length=100)

class Complaint(models.Model):
    USER=models.ForeignKey(UserProfile,on_delete=models.CASCADE)
    date=models.DateField()
    reply=models.CharField(max_length=500)
    complaint=models.CharField(max_length=500)
    status=models.CharField(max_length=100)

class Review(models.Model):
    USER=models.ForeignKey(UserProfile,on_delete=models.CASCADE)
    date=models.DateField()
    review=models.CharField(max_length=500)
    rating=models.CharField(max_length=50)

class Post(models.Model):
    USER=models.ForeignKey(UserProfile,on_delete=models.CASCADE)
    photo=models.CharField(max_length=100)
    date=models.DateField()
    time = models.CharField(max_length=50)
    caption=models.CharField(max_length=200)
    location=models.CharField(max_length=50)

class Request(models.Model):
    FROM=models.ForeignKey(User,on_delete=models.CASCADE,related_name='FROM')
    TO=models.ForeignKey(User,on_delete=models.CASCADE,related_name='TO')
    time=models.CharField(max_length=50)
    status=models.CharField(max_length=50)
    date=models.DateField()

class Like(models.Model):
    USER=models.ForeignKey(UserProfile,on_delete=models.CASCADE)
    POST=models.ForeignKey(Post,on_delete=models.CASCADE)
    time=models.CharField(max_length=50)
    date=models.DateField()

class Comments(models.Model):
    time=models.CharField(max_length=50)
    date=models.DateField()
    comments=models.CharField(max_length=200)
    Reply=models.CharField(max_length=100)
    USER=models.ForeignKey(UserProfile,on_delete=models.CASCADE)
    POST=models.ForeignKey(Post,on_delete=models.CASCADE)

class MessageChat(models.Model):
    FROM=models.ForeignKey(User,on_delete=models.CASCADE,related_name='FROM_user')
    TO=models.ForeignKey(User,on_delete=models.CASCADE,related_name='TO_user')
    time=models.CharField(max_length=50)
    date=models.DateField()
    message=models.CharField(max_length=500)

class Notifications(models.Model):
    POST = models.ForeignKey(Post, on_delete=models.CASCADE)
    USER = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    time = models.CharField(max_length=50)
    date = models.DateField()
    status = models.CharField(max_length=50)
    bottom=models.CharField(max_length=100)
    left = models.CharField(max_length=100)
    right = models.CharField(max_length=100)
    top = models.CharField(max_length=100)

class ReportedPost(models.Model):
    POST = models.ForeignKey(Post, on_delete=models.CASCADE)
    REPORTED_BY = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    reason = models.CharField(max_length=200)
    date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=50, default='pending')

