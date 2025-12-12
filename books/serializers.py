from rest_framework import serializers
from .models import Book, Loan
from users.serializers import UserSerializer


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'isbn', 'quantity', 'price', 
                  'description', 'page_count', 'status', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class LoanSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    book = BookSerializer(read_only=True)
    user_id = serializers.IntegerField(write_only=True, required=False)
    book_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Loan
        fields = ['id', 'user', 'user_id', 'book', 'book_id', 'borrow_date', 
                  'return_date', 'status', 'created_at', 'updated_at']
        read_only_fields = ['id', 'borrow_date', 'return_date', 'status', 'created_at', 'updated_at']

    def create(self, validated_data):
        # Get user from request if not provided
        request = self.context.get('request')
        if request and request.user:
            validated_data['user'] = request.user
        return super().create(validated_data)


class BorrowBookSerializer(serializers.Serializer):
    book_id = serializers.IntegerField(required=True)


class ReturnBookSerializer(serializers.Serializer):
    loan_id = serializers.IntegerField(required=True)

