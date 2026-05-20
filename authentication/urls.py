from django.urls import path
from .views import register, login, registerRole, update, updateWithImage, get_user_by_id, get_all_users

urlpatterns = [        

    path('register/', register),    
    path('login/', login),
    path('registerRole/', registerRole),
    path('update/<int:user>/', update),
    path('upload/<int:user>/', updateWithImage),

    path('getUserInfo/<int:user>/', get_user_by_id),
    path('getUsersInfo/', get_all_users),


]



'''
    path('register', register),    
    path('login', login),
    path('registerRole', registerRole),
    path('update/<user>', update),
    path('upload/<user>', updateWithImage),

    path('getUserInfo/<user>', get_user_by_id),
    path('getUsersInfo', get_all_users),
'''
