from django.urls import path
from .views import (
    MAEModelListView, MAEModelDetailView,
    MAEInferenceView, MAEInferenceResultListView,
    MAEInferenceResultDetailView, MAEImageView
)

urlpatterns = [
    # MAE模型管理
    path('mae/', MAEModelListView.as_view(), name='mae-model-list'),
    path('mae/<int:pk>/', MAEModelDetailView.as_view(), name='mae-model-detail'),
    
    # MAE推理
    path('mae/inference/', MAEInferenceView.as_view(), name='mae-inference'),
    path('mae/results/', MAEInferenceResultListView.as_view(), name='mae-result-list'),
    path('mae/results/<int:pk>/', MAEInferenceResultDetailView.as_view(), name='mae-result-detail'),
    path('mae/results/<int:pk>/image/<str:image_type>/', MAEImageView.as_view(), name='mae-image'),
]
