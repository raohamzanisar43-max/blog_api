from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UserViewSet, PostViewSet, CommentViewSet,
    PostCommentsListView, TopPostsView,
    ActiveUsersView, MostActiveUserView,
)

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'posts', PostViewSet, basename='post')
router.register(r'comments', CommentViewSet, basename='comment')

urlpatterns = [
    path('', include(router.urls)),
    path('posts/<int:post_id>/comments/', PostCommentsListView.as_view(), name='post-comments'),
    path('top-posts/', TopPostsView.as_view(), name='top-posts'),
    path('active-users/', ActiveUsersView.as_view(), name='active-users'),
    path('most-active-user/', MostActiveUserView.as_view(), name='most-active-user'),
]