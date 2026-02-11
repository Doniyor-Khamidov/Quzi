from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.conf import settings
from rest_framework.exceptions import ValidationError

User = settings.AUTH_USER_MODEL

class Group(models.Model):
    name = models.CharField( max_length=50, unique=True)
    created_at = models.DateTimeField( auto_now_add=True)

    def __str__(self):
        return self.name

class Quiz(models.Model):
    title = models.CharField( max_length=255)
    description = models.TextField(blank=True, null=True)
    max_attempts = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    passing_score = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(0), MaxValueValidator(100)])
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    teacher = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    groups = models.ManyToManyField(Group, blank=True)

    def __str__(self):
        return self.title

class Question(models.Model):
    text = models.TextField(blank=True, null=True)
    image = models.ImageField(blank=True, null=True)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)

    def clean(self):
        if not self.text and not self.image:
            raise ValidationError("You must provide either a text or an image.")

    def __str__(self):
        return self.text or f"Question  #{self.id}"

class Answer(models.Model):
    text = models.TextField()
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['question'],
                condition=models.Q(is_correct=True),
                name='unique_answer',
            )
        ]

class Submission(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    student = models.ForeignKey(User, on_delete=models.CASCADE)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student}-{self.quiz.title}"

class SubmissionAnswer(models.Model):
    submission = models.ForeignKey(Submission, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    answer = models.ForeignKey(Answer, on_delete=models.CASCADE)

    is_correct = models.BooleanField(default=False)

    @property
    def is_correct(self):
        return self.answer.is_correct

    def __str__(self):
        return f" ID: {self.id}"

