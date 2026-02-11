from django.db import transaction
from rest_framework import serializers
from .models import Group, Quiz, Question, Answer, SubmissionAnswer, Submission
from rest_framework.generics import get_object_or_404
from users.models import User
from users.serializers import UserSerializer

class GroupSerializer(serializers.ModelSerializer):
    teacher = serializers.IntegerField(required=False)

    class Meta:
        model = Group
        fields = ('id', 'name','teacher', 'created_at')

        extra_kwargs = {'teacher': {'required': False, 'write_only': True},}

    def create(self, validated_data):
        teacher = None
        if validated_data.get('teacher'):
            teacher_id = validated_data.pop('teacher')
            teacher = get_object_or_404(User, pk=teacher_id, role='Teacher')
        group = Group.objects.create(**validated_data)
        if teacher:
            teacher.groups.add(group)
        return group


class QuizSafeSerializer(serializers.ModelSerializer):
    teacher = UserSerializer(read_only=True)
    groups = GroupSerializer(many=True,read_only=True)

    class Meta:
        model = Quiz
        fields = '__all__'

class QuizSerializer(serializers.ModelSerializer):

    class Meta:
        model = Quiz
        fields = '__all__'

class AnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Answer
        fields = ['id', 'text', 'is_correct']

class QuestionSerializer(serializers.ModelSerializer):
    answers = AnswerSerializer(many=True, write_only=True)

    class Meta:
        model = Question
        fields = '__all__'

    def validate(self, data):
        if not data.get('text') and not data.get('image'):
            raise serializers.ValidationError({'text': 'Please provide a text or an image'})

        answers = data.get('answers', [])
        correct_count = sum(1 for a in answers if a.get('is_correct'))

        if correct_count != 1:
            raise serializers.ValidationError({'is_correct': 'You must answer  one correct answer.'})

        return data

class QuizCreateSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, write_only=True)
    groups = serializers.PrimaryKeyRelatedField(many=True,queryset=Group.objects.all())

    class Meta:
        model = Quiz
        fields = ( 'title',
            'description',
            'groups',
            'max_attempts',
            'passing_score',
            'is_active',
            'questions')

    def create(self, validated_data):
        question_data = validated_data.pop('questions')
        groups = validated_data.pop('groups')

        user = self.context['request'].user
        validated_data['teacher'] = user

        with transaction.atomic():
            quiz = Quiz.objects.create(**validated_data)
            quiz.groups.set(groups)

            for q_data in question_data:
                answer_data = q_data.pop('answers')
                question = Question.objects.create(quiz=quiz, **q_data)

                for ans in answer_data:
                    Answer.objects.create(question=question, **ans)

        return quiz

class QuestionGetSerializer(serializers.ModelSerializer):
    answers = AnswerSerializer(many=True, read_only=True, source='answer_set')

    class Meta:
        model = Question
        fields = ('id', 'text', 'answers')


class QuizGetSerializer(serializers.ModelSerializer):
    questions = QuestionGetSerializer(many=True, read_only=True, source='question_set')
    groups = serializers.StringRelatedField(many=True)
    teacher = UserSerializer(read_only=True)

    class Meta:
        model = Quiz
        fields = '__all__'

class SubmissionAnswerSerializer(serializers.ModelSerializer):
    questions = serializers.IntegerField()
    answer = serializers.IntegerField()

    class Meta:
        model = SubmissionAnswer
        fields = '__all__'

class SubmissionCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Submission
        fields = '__all__'


    quiz =serializers.IntegerField()
    answers = SubmissionAnswerSerializer(many=True)

    def validate(self, data):
        user = self.context['request'].user
        quiz_id = data['quiz']
        answers = data['answers']

        quiz = Quiz.objects.get(id=quiz_id)

        attempts = Submission.objects.filter(student=user, quiz=quiz).count()
        if attempts >= quiz.max_attempts:
            raise serializers.ValidationError({'max_attempts': 'Maximum number of attempts is reached'})

        question_ids = quiz.question_set.values_list('id', flat=True)

        used_questions = set()
        for item in answers:
            q = item['question']
            a = item['answer']

            if q not in question_ids:
                raise serializers.ValidationError({'question': f'Question {q} does not exist'})

            answer = Answer.objects.get(id=a)
            if answer.question_id != q:
                raise serializers.ValidationError({'answer': f'Answer {a} does not exist'})

            if q in used_questions:
                raise serializers.ValidationError({'answer': f'Answer {a} already exists'})

            used_questions.add(q)

        data['quiz_obj'] = quiz
        return data

    def create(self, validated_data):
        user = self.context['request'].user
        quiz = validated_data('quiz_obj')
        answers_data = validated_data.pop('answers')


        with transaction.atomic():
            submission = Submission.objects.create(student=user, quiz=quiz)

            correct = 0
            for item in answers_data:
                q_id = item['question']
                a_id = item['answer']

                answer = Answer.objects.get(id=a_id)
                if answer.is_correct:
                    correct += 1

                SubmissionAnswer.objects.create(
                    submission=submission,
                    question_id=q_id,
                    answer=answer
                )
        total = quiz.question_set.count()
        score = round(correct / total * 100, 2)

        return {
            "submission_id": submission.id,
            "correct": correct,
            "total": total,
            "score": score,
            "passed": score >= (quiz.passing_score or 0)
        }
