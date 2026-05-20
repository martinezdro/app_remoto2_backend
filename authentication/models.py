from django.db import models
import uuid

# Create your models here.

class Role(models.Model):
	id = models.UUIDField(		
		primary_key = True,
		default=uuid.uuid4,
		editable = False
	)

	name = models.CharField(max_length=36, unique=True)
	image = models.CharField(max_length=255)
	route = models.CharField(max_length=255)

	created_at=models.DateTimeField(auto_now_add=True)
	updated_at=models.DateTimeField(auto_now=True)

	class Meta:
		db_table ='roles'
