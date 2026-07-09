from django.urls import path
from .views import InitiatePaymentView, SandboxCallbackView, InvoiceView

urlpatterns = [
    path("initiate/", InitiatePaymentView.as_view(), name="initiate-payment"),
    path("<int:payment_id>/sandbox_callback/", SandboxCallbackView.as_view(), name="sandbox-callback"),
    path("invoice/<int:order_id>/", InvoiceView.as_view(), name="invoice"),
]
