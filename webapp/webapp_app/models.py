from django.db import models
from shared_models.models import SharedUser


class Post(models.Model):
    user = models.ForeignKey(SharedUser, on_delete=models.PROTECT, related_name='posts', verbose_name='投稿者')
    title = models.CharField(max_length=200, verbose_name='タイトル')
    body = models.TextField(verbose_name='本文')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='投稿日時')

    class Meta:
        db_table = 'webapp_post'
        verbose_name = '投稿'
        verbose_name_plural = '投稿'
        ordering = ['-created_at']

    def __str__(self):
        return self.title
