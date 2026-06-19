from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    full_name = models.CharField('ФИО', max_length=255)
    birth_date = models.DateField('Дата рождения')
    phone = models.CharField('Телефон', max_length=20)

    def __str__(self):
        return self.username


class Application(models.Model):
    STATUS_NEW = 'new'
    STATUS_PROGRESS = 'progress'
    STATUS_DONE = 'done'
    STATUS_CHOICES = [
        (STATUS_NEW, 'Новая'),
        (STATUS_PROGRESS, 'Идет обучение'),
        (STATUS_DONE, 'Обучение завершено'),
    ]
    TRANSPORT_CHOICES = [
        ('boat', 'Катер'),
        ('liner', 'Круизный лайнер'),
        ('yacht', 'Яхта'),
    ]
    PAYMENT_CHOICES = [
        ('cash', 'Наличные'),
        ('card', 'Банковская карта'),
        ('online', 'Онлайн-оплата'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    transport = models.CharField('Вид транспорта', max_length=10, choices=TRANSPORT_CHOICES)
    start_date = models.DateField('Дата начала обучения')
    payment = models.CharField('Способ оплаты', max_length=10, choices=PAYMENT_CHOICES)
    status = models.CharField('Статус', max_length=10, choices=STATUS_CHOICES, default=STATUS_NEW)
    created_at = models.DateTimeField('Дата подачи', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Заявка №{self.pk} — {self.get_transport_display()}'

    @property
    def is_reviewable(self):
        return self.status != self.STATUS_NEW


class Review(models.Model):
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='review')
    text = models.TextField('Отзыв')
    created_at = models.DateTimeField('Дата отзыва', auto_now_add=True)

    def __str__(self):
        return f'Отзыв к заявке №{self.application_id}'
