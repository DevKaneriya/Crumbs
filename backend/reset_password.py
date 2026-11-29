#!/usr/bin/env python
"""
Quick script to reset admin password
Usage: python reset_password.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

# Get username
username = input("Enter username (default: admin): ").strip() or "admin"

try:
    user = User.objects.get(username=username)
    new_password = input(f"Enter new password for '{username}': ")
    user.set_password(new_password)
    user.save()
    print(f"✓ Password successfully changed for user '{username}'")
except User.DoesNotExist:
    print(f"✗ User '{username}' does not exist")
    print("\nAvailable superusers:")
    for su in User.objects.filter(is_superuser=True):
        print(f"  - {su.username} ({su.email})")
