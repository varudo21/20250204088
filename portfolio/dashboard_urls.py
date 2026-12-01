from django.urls import path

from . import dashboard_views as dv

urlpatterns = [
    path("login/", dv.PainelLoginView.as_view(), name="painel_login"),
    path("logout/", dv.PainelLogoutView.as_view(), name="painel_logout"),
    path("", dv.DashboardIndexView.as_view(), name="painel_index"),
    path("mensajen/", dv.MessageListView.as_view(), name="painel_mensajen"),
    path("mensajen/<int:pk>/", dv.MessageDetailView.as_view(), name="painel_mensajen_detallu"),
    path("mensajen/<int:pk>/lee/", dv.MessageMarkReadView.as_view(), name="painel_mensajen_lee"),
    path("mensajen/<int:pk>/hamoos/", dv.MessageDeleteView.as_view(), name="painel_mensajen_hamoos"),
]

for key, cfg in dv.CONFIGS.items():
    ListV, CreateV, UpdateV, DeleteV = dv.make_crud(cfg)
    urlpatterns += [
        path(f"{key}/", ListV.as_view(), name=cfg.url_list),
        path(f"{key}/foun/", CreateV.as_view(), name=cfg.url_add),
        path(f"{key}/<int:pk>/hadia/", UpdateV.as_view(), name=cfg.url_edit),
        path(f"{key}/<int:pk>/hamoos/", DeleteV.as_view(), name=cfg.url_delete),
    ]
