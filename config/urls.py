from django.conf import settings
from django.urls import include, path, re_path
from django.views.static import serve

urlpatterns = [
    path("", include("app.urls")),
    # Imagens dos produtos (kit + uploads). Em produção, deixe o servidor web servir public/.
    re_path(
        r"^arquivos/(?P<path>(imagens|uploads)/.+)$",
        serve,
        {"document_root": settings.MEDIA_ROOT},
    ),
]

handler403 = "app.views.acesso_negado"
handler404 = "app.views.nao_encontrado"
