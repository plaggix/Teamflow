from django.contrib import admin
from .models import User, Project, Task, Comment, Attachment, Notification

admin.site.register(User)
admin.site.register(Project)
admin.site.register(Task)
admin.site.register(Comment)
admin.site.register(Attachment)
admin.site.register(Notification)