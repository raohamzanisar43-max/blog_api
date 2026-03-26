from rest_framework import viewsets, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Count
from drf_spectacular.utils import extend_schema

from .models import User, Post, Comment
from .serializers import (
    UserSerializer, PostSerializer, CommentSerializer,
    TopPostSerializer, ActiveUserSerializer,
)


class UserViewSet(viewsets.ModelViewSet):
    """Create, list, retrieve, update, delete users."""
    queryset = User.objects.all()
    serializer_class = UserSerializer


class PostViewSet(viewsets.ModelViewSet):
    """
    Full CRUD for posts.
    Each post is annotated with comment_count using Django ORM.
    """
    serializer_class = PostSerializer

    def get_queryset(self):
        # ORM optimization: annotate + select_related in one query
        return (
            Post.objects
            .annotate(comment_count=Count('comments'))
            .select_related('user')
            .order_by('-created_at')
        )


class CommentViewSet(viewsets.ModelViewSet):
    """Full CRUD for comments."""
    serializer_class = CommentSerializer

    def get_queryset(self):
        return Comment.objects.select_related('user', 'post').order_by('-created_at')


class PostCommentsListView(generics.ListCreateAPIView):
    """
    GET  /api/posts/<post_id>/comments/ — all comments for one post, newest first
    POST /api/posts/<post_id>/comments/ — add a comment to a post
    """
    serializer_class = CommentSerializer

    def get_queryset(self):
        return (
            Comment.objects
            .filter(post_id=self.kwargs['post_id'])
            .select_related('user')
            .order_by('-created_at')
        )

    def perform_create(self, serializer):
        serializer.save(post_id=self.kwargs['post_id'])


class TopPostsView(APIView):
    """
    ORM Query 1 — Top 3 posts with the highest number of comments.
    Uses annotate(Count) + order_by + slice [:3]
    Returns: title, comment_count
    """
    @extend_schema(responses=TopPostSerializer(many=True))
    def get(self, request):
        top_posts = (
            Post.objects
            .annotate(comment_count=Count('comments'))
            .order_by('-comment_count')
            .values('title', 'comment_count')[:3]
        )
        return Response(list(top_posts))


class ActiveUsersView(APIView):
    """
    ORM Query 2 — Users who have written more than 3 comments.
    Uses annotate + filter(total_comments__gt=3)
    Returns: user name, total comment count
    """
    @extend_schema(responses=ActiveUserSerializer(many=True))
    def get(self, request):
        users = (
            User.objects
            .annotate(total_comments=Count('comments'))
            .filter(total_comments__gt=3)
            .order_by('-total_comments')
            .values('name', 'total_comments')
        )
        return Response(list(users))


class MostActiveUserView(APIView):
    """
    ORM Query 3 — The single most active user (highest comment count).
    Uses annotate + order_by + first()
    """
    @extend_schema(responses=ActiveUserSerializer)
    def get(self, request):
        user = (
            User.objects
            .annotate(total_comments=Count('comments'))
            .order_by('-total_comments')
            .first()
        )
        if not user:
            return Response({'detail': 'No users found.'}, status=404)
        return Response({'name': user.name, 'total_comments': user.total_comments})