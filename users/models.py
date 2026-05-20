from django.db import models
# Create your models here


class User(models.Model):
	id = models.AutoField(primary_key=True)
	
	name=models.CharField(max_length=255)
	lastname=models.CharField(max_length=255)
	email = models.EmailField(unique=True)
	phone= models.CharField(max_length=20)
	
	image=models.CharField(
		max_length=255,
		null=True,
		blank=True
	)
	
	password=models.CharField(max_length=255)
	
	notification_token=models.CharField(
		max_length=255,
		null=True,
		blank=True
	)
	
	created_at=models.DateTimeField(auto_now_add=True)
	updated_at=models.DateTimeField(auto_now=True)

	## para establecer relaciones entre tablas ##
	roles = models.ManyToManyField(
		'authentication.Role',
		through = 'UserHasRoles',
		related_name='users'
	)

	class Meta:
		db_table ='users'



class UserHasRoles(models.Model):
	user = models.ForeignKey(
		'User', 
		on_delete=models.CASCADE
	)

	role = models.ForeignKey(
		'authentication.Role', 
		on_delete=models.CASCADE
	)

	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		db_table = 'user_has_roles'
		unique_together = ('user', 'role')

