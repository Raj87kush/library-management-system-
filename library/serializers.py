from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Book, Member, BorrowRecord, BookReview, BookReservation

class BookSerializer(serializers.ModelSerializer):
    average_rating = serializers.SerializerMethodField()
    total_reviews = serializers.SerializerMethodField()
    times_borrowed = serializers.SerializerMethodField()
    
    class Meta:
        model = Book
        fields = '__all__'
    
    def get_average_rating(self, obj):
        return obj.average_rating()
    
    def get_total_reviews(self, obj):
        return obj.total_reviews()
    
    def get_times_borrowed(self, obj):
        return obj.times_borrowed()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']

class MemberSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Member
        fields = '__all__'

class BorrowRecordSerializer(serializers.ModelSerializer):
    member_name = serializers.CharField(source='member.name', read_only=True)
    book_title = serializers.CharField(source='book.title', read_only=True)
    book_author = serializers.CharField(source='book.author', read_only=True)
    days_overdue = serializers.SerializerMethodField()
    is_overdue = serializers.SerializerMethodField()
    
    class Meta:
        model = BorrowRecord
        fields = '__all__'
    
    def get_days_overdue(self, obj):
        return obj.get_days_overdue()
    
    def get_is_overdue(self, obj):
        return obj.is_overdue()

class BorrowBookSerializer(serializers.Serializer):
    book_id = serializers.IntegerField()
    member_id = serializers.IntegerField()
    due_date = serializers.DateTimeField()

class ReturnBookSerializer(serializers.Serializer):
    borrow_record_id = serializers.IntegerField()


class BookReviewSerializer(serializers.ModelSerializer):
    member_name = serializers.CharField(source='member.name', read_only=True)
    book_title = serializers.CharField(source='book.title', read_only=True)
    
    class Meta:
        model = BookReview
        fields = '__all__'

class BookReservationSerializer(serializers.ModelSerializer):
    member_name = serializers.CharField(source='member.name', read_only=True)
    book_title = serializers.CharField(source='book.title', read_only=True)
    
    class Meta:
        model = BookReservation
        fields = '__all__'
