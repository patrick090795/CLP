import json

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.db.models import Avg, Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from taggit.models import Tag

from ceremo_app.forms import UserRegisterForm
from ceremo_app.models import Category, Item, ItemReview, User, Vendor
from ceremo_app.serializers import (
    CategorySerializer,
    ItemSerializer,
    MyTokenObtainPairSerializer,
    RegisterSerializer,
    VendorSerializer,
)


class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer


class CategoryListAPIView(generics.ListAPIView):
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Category.objects.annotate(item_count=Count("category")).order_by("title")


class VendorListAPIView(generics.ListAPIView):
    serializer_class = VendorSerializer
    permission_classes = [AllowAny]
    queryset = Vendor.objects.all().order_by("full_name")


class VendorDetailAPIView(generics.RetrieveAPIView):
    serializer_class = VendorSerializer
    permission_classes = [AllowAny]
    lookup_field = "vid"
    queryset = Vendor.objects.all()


class ItemListAPIView(generics.ListAPIView):
    serializer_class = ItemSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = (
            Item.objects.select_related("category", "vendor")
            .prefetch_related("tags")
            .filter(item_status="published")
            .annotate(avg_rating=Avg("reviews__rating"))
            .order_by("-created_at")
        )

        category = self.request.query_params.get("category")
        vendor = self.request.query_params.get("vendor")
        tag = self.request.query_params.get("tag")
        search = self.request.query_params.get("search")

        if category:
            queryset = queryset.filter(category__cid=category)
        if vendor:
            queryset = queryset.filter(vendor__vid=vendor)
        if tag:
            queryset = queryset.filter(tags__slug=tag)
        if search:
            queryset = queryset.filter(title__icontains=search)

        return queryset.distinct()


class ItemDetailAPIView(generics.RetrieveAPIView):
    serializer_class = ItemSerializer
    permission_classes = [AllowAny]
    lookup_field = "iid"

    def get_queryset(self):
        return (
            Item.objects.select_related("category", "vendor")
            .prefetch_related("tags")
            .filter(item_status="published")
            .annotate(avg_rating=Avg("reviews__rating"))
        )


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def dashboard(request):
    if request.method == "GET":
        response = f"Congratulations {request.user}, your API responded to GET."
        return Response({"response": response}, status=status.HTTP_200_OK)

    text = "Hello buddy"
    response = f"Congratulations, your API responded to POST request with text: {text}"
    return Response({"response": response}, status=status.HTTP_200_OK)


def homepage_view(request):
    return render(request, "index.html", {"homepage": "homepage"})


@require_http_methods(["GET", "POST"])
def register_View(request):
    form = UserRegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        new_user = form.save()
        login(request, new_user)
        messages.success(
            request,
            f"Hey {new_user.username}, your account has been created successfully.",
        )
        return redirect("homepage")

    return render(request, "signup.html", {"form": form})


@csrf_exempt
@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return redirect("homepage")

    if request.method == "GET":
        return render(request, "signin.html", {})

    is_json = request.content_type and "application/json" in request.content_type
    if is_json:
        try:
            payload = json.loads(request.body.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({"detail": "Invalid JSON payload."}, status=400)
        email = (payload.get("email") or "").strip()
        password = payload.get("password") or ""
    else:
        email = (request.POST.get("email") or "").strip()
        password = request.POST.get("password") or ""

    user = authenticate(request, username=email, password=password)
    if user is None:
        if is_json:
            return JsonResponse({"detail": "Invalid email or password."}, status=400)
        messages.warning(request, "Invalid email or password.")
        return render(request, "signin.html", {}, status=400)

    login(request, user)
    if is_json:
        return JsonResponse(
            {
                "detail": "Login successful.",
                "user": {"id": user.id, "email": user.email, "username": user.username},
            }
        )
    messages.success(request, "Login successful.")
    return redirect("homepage")


def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect("homepage")


def item_list_view(request):
    items = (
        Item.objects.select_related("category", "vendor")
        .filter(item_status="published")
        .order_by("-created_at")
    )
    return render(request, "item_list.html", {"items": items})


def item_detail_view(request, iid):
    item = get_object_or_404(Item.objects.select_related("category", "vendor"), iid=iid)
    item_images = item.i_images.all()
    related_items = (
        Item.objects.filter(category=item.category, item_status="published")
        .exclude(iid=iid)
        .order_by("-created_at")[:4]
    )
    reviews = ItemReview.objects.filter(item=item).order_by("-date")
    avg_rating = ItemReview.objects.filter(item=item).aggregate(rating=Avg("rating"))

    context = {
        "item": item,
        "item_images": item_images,
        "related_items": related_items,
        "reviews": reviews,
        "avg_rating": avg_rating.get("rating"),
    }
    return render(request, "item_detail.html", context)


def category_list_view(request):
    categories = Category.objects.annotate(item_count=Count("category")).order_by("title")
    return render(request, "category_list.html", {"categories": categories})


def item_category_list_view(request, cid):
    category = get_object_or_404(Category, cid=cid)
    items = Item.objects.filter(item_status="published", category=category).order_by(
        "-created_at"
    )
    return render(request, "item_list.html", {"items": items, "category": category})


def vendor_list_view(request):
    vendors = Vendor.objects.all().order_by("full_name")
    return render(request, "vendor_list.html", {"vendors": vendors})


def vendor_detail_view(request, vid):
    vendor = get_object_or_404(Vendor, vid=vid)
    items = Item.objects.filter(vendor=vendor, item_status="published").order_by("-created_at")
    return render(request, "vendor_detail.html", {"vendor": vendor, "items": items})


def tag_list_view(request, tag=None):
    items = Item.objects.filter(item_status="published").order_by("-created_at")
    selected_tag = None
    if tag:
        selected_tag = get_object_or_404(Tag, slug=tag)
        items = items.filter(tags__in=[selected_tag])

    return render(
        request,
        "tag_list.html",
        {
            "tag": selected_tag,
            "items": items,
        },
    )
