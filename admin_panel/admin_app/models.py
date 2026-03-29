from django.db import models
from shared_models.models import SharedUser


class Inquiry(models.Model):
    class Status(models.TextChoices):
        OPEN = 'open', '未対応'
        IN_PROGRESS = 'in_progress', '対応中'
        RESOLVED = 'resolved', '解決済'
        CLOSED = 'closed', 'クローズ'

    user = models.ForeignKey(SharedUser, on_delete=models.PROTECT, related_name='inquiries', verbose_name='ユーザー')
    subject = models.CharField(max_length=200, verbose_name='件名')
    body = models.TextField(verbose_name='問い合わせ内容')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN, verbose_name='ステータス')
    operator_name = models.CharField(max_length=100, blank=True, default='', verbose_name='対応者')
    note = models.TextField(blank=True, default='', verbose_name='対応メモ')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='受付日時')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新日時')

    class Meta:
        db_table = 'admin_inquiry'
        verbose_name = '問い合わせ'
        verbose_name_plural = '問い合わせ'
        ordering = ['-created_at']

    def __str__(self):
        return f'[{self.get_status_display()}] {self.subject}'
