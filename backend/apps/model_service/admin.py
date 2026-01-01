from django.contrib import admin
from .models import MAEModel, MAEInferenceResult


@admin.register(MAEModel)
class MAEModelAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'version', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'version')
    ordering = ('-created_at',)


@admin.register(MAEInferenceResult)
class MAEInferenceResultAdmin(admin.ModelAdmin):
    list_display = ('id', 'source_file', 'model', 'status', 'psnr', 'ssim', 'processing_time', 'created_at')
    list_filter = ('status', 'model')
    ordering = ('-created_at',)
