#!/usr/bin/env python3
"""
Test script to verify image updates are working correctly for blog posts, projects, and team members.
This script tests the PUT endpoints to ensure image_url fields are being updated in the database.

Usage:
    python test_image_update.py

Requirements:
    - Backend must be running
    - You need valid admin credentials
    - At least one blog post, project, and team member in the database
"""

import requests
import json

# Configuration
BASE_URL = "https://backend.asedoenergygroup.com"  # Change this if testing locally
API_URL = f"{BASE_URL}/api"

# Admin credentials - replace with your actual credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "your_admin_password"  # CHANGE THIS


def login():
    """Login and get access token"""
    print("🔐 Logging in...")
    response = requests.post(
        f"{API_URL}/auth/login",
        data={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        }
    )

    if response.status_code == 200:
        token = response.json()["access_token"]
        print("✓ Login successful!")
        return token
    else:
        print(f"✗ Login failed: {response.status_code}")
        print(response.text)
        return None


def test_blog_image_update(token):
    """Test updating blog post image"""
    print("\n📝 Testing Blog Post Image Update...")
    headers = {"Authorization": f"Bearer {token}"}

    # Get first blog post
    response = requests.get(f"{API_URL}/blog?published_only=false")
    if response.status_code != 200 or not response.json():
        print("✗ No blog posts found to test")
        return False

    post = response.json()[0]
    post_id = post["id"]
    old_image = post.get("image_url", "None")

    print(f"  Post ID: {post_id}")
    print(f"  Current image: {old_image}")

    # Update with new image URL
    new_image = "/uploads/test/blog-image-update.webp"
    update_data = {"image_url": new_image}

    response = requests.put(
        f"{API_URL}/blog/{post_id}",
        json=update_data,
        headers=headers
    )

    if response.status_code == 200:
        updated_post = response.json()
        if updated_post["image_url"] == new_image:
            print(f"  ✓ Image updated successfully!")
            print(f"    Old: {old_image}")
            print(f"    New: {updated_post['image_url']}")
            return True
        else:
            print(f"  ✗ Image NOT updated in database!")
            print(f"    Expected: {new_image}")
            print(f"    Got: {updated_post.get('image_url', 'None')}")
            return False
    else:
        print(f"  ✗ Update failed: {response.status_code}")
        print(f"    {response.text}")
        return False


def test_project_image_update(token):
    """Test updating project image"""
    print("\n🏗️  Testing Project Image Update...")
    headers = {"Authorization": f"Bearer {token}"}

    # Get first project
    response = requests.get(f"{API_URL}/projects")
    if response.status_code != 200 or not response.json():
        print("✗ No projects found to test")
        return False

    project = response.json()[0]
    project_id = project["id"]
    old_image = project.get("image_url", "None")

    print(f"  Project ID: {project_id}")
    print(f"  Current image: {old_image}")

    # Update with new image URL
    new_image = "/uploads/test/project-image-update.webp"
    update_data = {"image_url": new_image}

    response = requests.put(
        f"{API_URL}/projects/{project_id}",
        json=update_data,
        headers=headers
    )

    if response.status_code == 200:
        updated_project = response.json()
        if updated_project["image_url"] == new_image:
            print(f"  ✓ Image updated successfully!")
            print(f"    Old: {old_image}")
            print(f"    New: {updated_project['image_url']}")
            return True
        else:
            print(f"  ✗ Image NOT updated in database!")
            print(f"    Expected: {new_image}")
            print(f"    Got: {updated_project.get('image_url', 'None')}")
            return False
    else:
        print(f"  ✗ Update failed: {response.status_code}")
        print(f"    {response.text}")
        return False


def test_team_image_update(token):
    """Test updating team member image"""
    print("\n👥 Testing Team Member Image Update...")
    headers = {"Authorization": f"Bearer {token}"}

    # Get first team member
    response = requests.get(f"{API_URL}/team?published_only=false")
    if response.status_code != 200 or not response.json():
        print("✗ No team members found to test")
        return False

    member = response.json()[0]
    member_id = member["id"]
    old_image = member.get("image_url", "None")

    print(f"  Member ID: {member_id}")
    print(f"  Current image: {old_image}")

    # Update with new image URL
    new_image = "/uploads/test/team-image-update.webp"
    update_data = {"image_url": new_image}

    response = requests.put(
        f"{API_URL}/team/{member_id}",
        json=update_data,
        headers=headers
    )

    if response.status_code == 200:
        updated_member = response.json()
        if updated_member["image_url"] == new_image:
            print(f"  ✓ Image updated successfully!")
            print(f"    Old: {old_image}")
            print(f"    New: {updated_member['image_url']}")
            return True
        else:
            print(f"  ✗ Image NOT updated in database!")
            print(f"    Expected: {new_image}")
            print(f"    Got: {updated_member.get('image_url', 'None')}")
            return False
    else:
        print(f"  ✗ Update failed: {response.status_code}")
        print(f"    {response.text}")
        return False


def main():
    print("=" * 60)
    print("IMAGE UPDATE TEST SUITE")
    print("=" * 60)

    # Login
    token = login()
    if not token:
        print("\n❌ Cannot proceed without authentication")
        return

    # Run tests
    results = {
        "blog": test_blog_image_update(token),
        "project": test_project_image_update(token),
        "team": test_team_image_update(token)
    }

    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name.capitalize()}: {status}")

    total = len(results)
    passed = sum(results.values())

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All image update tests passed!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check the image update logic.")


if __name__ == "__main__":
    main()
