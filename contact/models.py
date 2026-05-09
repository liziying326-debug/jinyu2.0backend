from django.db import models


class ContactMessage(models.Model):
    name = models.CharField(max_length=200, verbose_name='姓名')
    email = models.EmailField(blank=True, default='', verbose_name='邮箱')
    phone = models.CharField(max_length=50, blank=True, default='', verbose_name='电话')
    company = models.CharField(max_length=300, blank=True, default='', verbose_name='公司')
    message = models.TextField(verbose_name='留言内容')
    is_read = models.BooleanField(default=False, verbose_name='已读')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='提交时间')

    class Meta:
        verbose_name = '联系留言'
        verbose_name_plural = '联系留言'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} - {self.created_at:%Y-%m-%d}'

    def mark_as_read(self):
        self.is_read = True
        self.save(update_fields=['is_read'])
