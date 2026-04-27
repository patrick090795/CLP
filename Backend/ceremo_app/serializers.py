from django.core.exceptions import ObjectDoesNotExist
from django.contrib.auth.password_validation import validate_password
from django.utils.html import strip_tags
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from ceremo_app.models import Category, Item, User, Vendor


def absolute_media_url(request, image_field):
    if not image_field:
        return ""

    try:
        url = image_field.url
    except ValueError:
        return ""

    if request:
        return request.build_absolute_uri(url)
    return url


def user_profile(user):
    try:
        profile = getattr(user, "profile", None)
        if callable(profile):
            return profile()
        return profile
    except ObjectDoesNotExist:
        return None


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email")


class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        profile = user_profile(user)
        
        token["full_name"] = profile.full_name if profile else user.username
        token["username"] = user.username
        token["email"] = user.email
        token["bio"] = profile.bio if profile else ""
        token["image"] = str(profile.image) if profile else ""
        token["verified"] = profile.verified if profile else False
        return token


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True, required=True, validators=[validate_password])
    confirmPassword = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = ("id", "email", "username", "password", "confirmPassword")
        read_only_fields = ("id",)

    def validate(self, attrs):
        if attrs["password"] != attrs["confirmPassword"]:
            raise serializers.ValidationError(
                {"password": "Password fields didn't match."})

        return attrs

    def create(self, validated_data):
        validated_data.pop("confirmPassword", None)
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
        )
        return user


class CategorySerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    item_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ("id", "cid", "title", "image_url", "item_count")

    def get_image_url(self, obj):
        return absolute_media_url(self.context.get("request"), obj.image)


class VendorSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    cover_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Vendor
        fields = (
            "id",
            "vid",
            "full_name",
            "title",
            "bio",
            "contact",
            "address",
            "verified",
            "image_url",
            "cover_image_url",
            "date_created",
        )

    def get_image_url(self, obj):
        return absolute_media_url(self.context.get("request"), obj.image)

    def get_cover_image_url(self, obj):
        return absolute_media_url(self.context.get("request"), obj.cover_image)


class ItemSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="title", read_only=True)
    img = serializers.SerializerMethodField()
    image_url = serializers.SerializerMethodField()
    category_title = serializers.CharField(source="category.title", read_only=True)
    vendor_name = serializers.CharField(source="vendor.full_name", read_only=True)
    clean_description = serializers.SerializerMethodField()
    originPrice = serializers.SerializerMethodField()
    discountPrice = serializers.SerializerMethodField()
    discountPercentage = serializers.SerializerMethodField()
    isNew = serializers.SerializerMethodField()
    isHot = serializers.BooleanField(source="featured", read_only=True)
    isFreeShipping = serializers.SerializerMethodField()
    star = serializers.SerializerMethodField()
    link = serializers.SerializerMethodField()
    tags = serializers.SerializerMethodField()

    class Meta:
        model = Item
        fields = (
            "id",
            "iid",
            "title",
            "name",
            "description",
            "clean_description",
            "img",
            "image_url",
            "category",
            "category_title",
            "vendor",
            "vendor_name",
            "price",
            "old_price",
            "originPrice",
            "discountPrice",
            "discountPercentage",
            "available_quantity",
            "stock_count",
            "min_rental_duration",
            "max_rental_duration",
            "item_status",
            "in_stock",
            "featured",
            "isNew",
            "isHot",
            "digital",
            "isFreeShipping",
            "star",
            "link",
            "tags",
            "created_at",
        )

    def get_img(self, obj):
        return self.get_image_url(obj)

    def get_image_url(self, obj):
        return absolute_media_url(self.context.get("request"), obj.image)

    def get_clean_description(self, obj):
        return strip_tags(obj.description or "")

    def get_originPrice(self, obj):
        return float(obj.old_price or 0)

    def get_discountPrice(self, obj):
        old_price = float(obj.old_price or 0)
        price = float(obj.price or 0)
        return max(old_price - price, 0)

    def get_discountPercentage(self, obj):
        old_price = float(obj.old_price or 0)
        if old_price <= 0:
            return 0
        discount = self.get_discountPrice(obj)
        return round((discount / old_price) * 100)

    def get_isNew(self, obj):
        return obj.item_status == "published"

    def get_isFreeShipping(self, obj):
        return True

    def get_star(self, obj):
        rating = getattr(obj, "avg_rating", None)
        if rating is None:
            rating = 0
        return max(0, min(int(round(rating)), 5))

    def get_link(self, obj):
        return f"/product/{obj.iid}"

    def get_tags(self, obj):
        return [tag.slug for tag in obj.tags.all()]


class  LoginFormSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    class Meta:
        model = User
        fields = ['email', 'password']
