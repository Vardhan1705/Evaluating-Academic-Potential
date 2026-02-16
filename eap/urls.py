from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='eap-index'),
    path('train/', views.train, name='eap-train'),
    path('predict/', views.predict, name='eap-predict'),
    path('status/', views.status, name='eap-status'),
    path('test/', views.test_api, name='eap-test'),
    path('models/', views.list_models, name='eap-models'),
    path('models/set/', views.set_active_model, name='eap-set-model'),
    path('datasets/', views.list_datasets, name='eap-datasets'),
    path('datasets/upload_ui/', views.upload_page, name='eap-upload-ui'),
    path('datasets/upload/', views.upload_and_train, name='eap-upload-train'),
    path('datasets/jobs/<str:job_id>/', views.job_status, name='eap-job-status'),
]
