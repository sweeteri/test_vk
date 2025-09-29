import importlib.util
import os
import pytest
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), '../scripts'))


class TestETLProcess:
    def test_data_structure(self):

        sample_post = {
            'userId': 1,
            'id': 1,
            'title': 'Test Title',
            'body': 'Test Body'
        }

        required_fields = ['userId', 'id', 'title', 'body']
        for field in required_fields:
            assert field in sample_post

    def test_aggregation_logic(self):

        test_posts = [
            {'userId': 1, 'id': 1},
            {'userId': 1, 'id': 2},
            {'userId': 2, 'id': 3},
            {'userId': 1, 'id': 4}
        ]

        user_counts = {}
        for post in test_posts:
            user_id = post['userId']
            user_counts[user_id] = user_counts.get(user_id, 0) + 1

        assert user_counts[1] == 3
        assert user_counts[2] == 1

        sorted_users = sorted(user_counts.items(), key=lambda x: x[1], reverse=True)
        assert sorted_users[0] == (1, 3)  # user_id=1 с 3 постами


def test_module_availability():
    scripts_path = os.path.join(os.path.dirname(__file__), '../scripts')

    extract_spec = importlib.util.find_spec('extract', scripts_path)
    assert extract_spec is not None, "Module 'extract' should be available"

    transform_spec = importlib.util.find_spec('transform', scripts_path)
    assert transform_spec is not None, "Module 'transform' should be available"


def test_actual_imports():
    try:
        from scripts import extract
        from scripts import transform

        assert hasattr(extract, 'ExtractService')
        assert hasattr(transform, 'TransformService')
    except ImportError as e:
        pytest.fail(f"Module import failed: {e}")
