"""
URL configuration for CyberBullying project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# from django.contrib import admin
from django.urls import path, include
from myapp import views

urlpatterns = [
    path('loginget/', views.login_get),
    path('loginpost/', views.login_post),
    path('user_login/', views.userlogin_post),

    path('viewuser/', views.view_user),
    path('viewcomplaint/', views.view_complaint),
    path('sendreply/<cid>', views.send_reply),
    path('send_reply_get/<cid>', views.send_reply_get),
    path('ratingsandreviews/', views.ratings_reviews),
    path('adminindex/', views.admin_index),
    path('changepasswordadmin/', views.change_password_admin),
    path('changepasswordadminpost/', views.change_password_admin_post),
    path('userregister/', views.user_register),
    path('userchangepassword/', views.change_password_user_post),
    path('user_view_profile/', views.user_view_profile),
    path('user_update_profile/', views.user_edit_profile),
    path('user_add_post/', views.user_add_post),
    path('user_view_post/', views.user_view_post),
    path('send_comment_reply/', views.send_comment_reply),
    # path('user_view_other_users/', views.user_view_other_users),
    path('user_view_other_post/', views.user_view_other_post),
    path('userviewcomment/', views.user_view_comments),
    path('user_add_comment/', views.user_add_comment),
    path('user_add_frd_request/', views.user_add_frd_request),
    path('user_view_frd_request_accept/', views.user_view_frd_request_accept),
    path('user_view_frd_request_rejected/', views.user_view_frd_request_rejected),
    # path('userviewfriendrequests/', views.user_view_frd_request_accept),
    path('user_send_complaint/', views.user_send_complaint),
    path('user_view_complaint_reply/', views.user_view_complaint_reply),
    path('user_add_rating/', views.user_add_rating),
    path('user_view_reviews/', views.user_view_rating),
    path('user_accept_friend/', views.user_accept_friend),
    path('user_reject_friend/', views.user_reject_friend),
    path('user_send_message/', views.user_send_message),
    path('user_view_chat/', views.user_view_chat),
    path('user_view_accepted_friends/', views.user_view_accepted_friends),
    path('block_user/<sid>',views.block_user),
    path('unblock_user/<sid>',views.unblock_user),
    path('user_view_recent_chats/',views.user_view_recent_chats),
    path('search_users/',views.search_users),
    path('check_friend_status/', views.check_friend_status),
    path('handle_friend_action/', views.handle_friend_action),
    path('userviewfriendrequests/', views.user_view_friend_requests),
    path('user_view_home_feed/', views.user_view_home_feed),
    path('user_delete_post/', views.user_delete_post),
    path('user_delete_account/', views.user_delete_account),
    path('user_report_post/', views.user_report_post),
    path('admin_view_reported_posts/', views.admin_view_reported_posts),
    path('admin_delete_reported_post/<post_id>', views.admin_delete_reported_post),
    path('user_toggle_like/', views.user_toggle_like, name='user_toggle_like'),
]
