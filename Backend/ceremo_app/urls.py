from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    CategoryListAPIView,
    ItemDetailAPIView,
    ItemListAPIView,
    MyTokenObtainPairView,
    RegisterView,
    VendorDetailAPIView,
    VendorListAPIView,
    category_list_view,
    homepage_view,
    item_category_list_view,
    item_detail_view,
    item_list_view,
    login_view,
    logout_view,
    register_View,
    tag_list_view,
    vendor_detail_view,
    vendor_list_view,
)

urlpatterns = [
    path('token/', MyTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('register/', RegisterView.as_view(), name='auth_register'),
    path('api/token/', MyTokenObtainPairView.as_view(), name='api_token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='api_token_refresh'),
    path('api/register/', RegisterView.as_view(), name='api_auth_register'),
    path('api/categories/', CategoryListAPIView.as_view(), name='api_categories'),
    path('api/vendors/', VendorListAPIView.as_view(), name='api_vendors'),
    path('api/vendors/<vid>/', VendorDetailAPIView.as_view(), name='api_vendor_detail'),
    path('api/items/', ItemListAPIView.as_view(), name='api_items'),
    path('api/items/<iid>/', ItemDetailAPIView.as_view(), name='api_item_detail'),
    path('home/', homepage_view, name='homepage'),
    path('signup/', register_View, name='sign-up'),
    path('sign-in/', login_view, name='sign-in'),
    path('sign-out/', logout_view, name='sign-out'),
    path('items/', item_list_view, name='items'),
    path('items/<iid>/', item_detail_view, name='items'),
    path('category/', category_list_view, name='categories'),
    path('category/<cid>/', item_category_list_view, name='item_category_list'),
    path('vendor/', vendor_list_view, name='vendors-list'),
    path('vendor/<vid>/',vendor_detail_view, name='vendors-detail'),
    path('items/tag/<slug:tag>/',tag_list_view, name='tagged_items')
]
