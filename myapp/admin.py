from django.contrib import admin
from .models import Category, Product, CartItem, Order
from django.utils.html import format_html

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name','slug')
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name','category','price','created','thumb','active')
    list_filter = ('category','active')
    search_fields = ('name','description')
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ('thumb',)

    def thumb(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="60" />', obj.image.url)
        return "-"
    thumb.short_description = "Image"

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id','email','total','status','created_at')
    list_filter = ('status','created_at')
    readonly_fields = ('stripe_payment_intent','razorpay_order_id')

