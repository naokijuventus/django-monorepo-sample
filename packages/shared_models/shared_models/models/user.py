from django.db import models


class SharedUser(models.Model):
    """両プロジェクトで共有するユーザーモデル"""

    user_id = models.CharField(
        max_length=255, unique=True, verbose_name='ユーザーID',
        help_text='外部サービス（LINE等）のユーザーID',
    )
    display_name = models.CharField(max_length=255, verbose_name='表示名')
    email = models.EmailField(blank=True, default='', verbose_name='メールアドレス')
    phone_number = models.CharField(max_length=20, blank=True, default='', verbose_name='電話番号')
    is_active = models.BooleanField(default=True, verbose_name='有効', help_text='論理削除用')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='登録日時')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新日時')

    class Meta:
        db_table = 'shared_user'
        verbose_name = 'ユーザー'
        verbose_name_plural = 'ユーザー'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.display_name} ({self.user_id})'
