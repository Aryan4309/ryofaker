"""
Relationship Tests
==================

Test foreign key relationships and referential integrity.
Uses manual relationship simulation since Faker doesn't have built-in foreign keys.
"""

import pytest
from faker import Faker
from collections import defaultdict


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def fake():
    """Create Faker instance."""
    return Faker()


# ============================================================================
# ONE-TO-MANY RELATIONSHIP TESTS
# ============================================================================

class TestOneToMany:
    """Test one-to-many relationships."""
    
    def test_simple_foreign_key(self, fake):
        """Test simple one-to-many foreign key."""
        # Generate parent records (users)
        users = []
        for _ in range(10):
            users.append({
                'id': fake.uuid4(),
                'name': fake.name(),
            })
        
        user_ids = [user['id'] for user in users]
        
        # Generate child records (orders) with foreign keys
        orders = []
        for _ in range(50):
            orders.append({
                'id': fake.uuid4(),
                'user_id': fake.random_element(elements=user_ids),
                'amount': fake.pydecimal(left_digits=3, right_digits=2, positive=True),
            })
        
        # Verify referential integrity
        order_user_ids = {order['user_id'] for order in orders}
        assert order_user_ids.issubset(set(user_ids)), "All order user_ids should reference existing users"
    
    def test_relationship_distribution(self, fake):
        """Test foreign key distribution."""
        # Generate users
        users = [{'id': fake.uuid4()} for _ in range(5)]
        user_ids = [user['id'] for user in users]
        
        # Generate posts referencing users
        posts = []
        for _ in range(100):
            posts.append({
                'id': fake.uuid4(),
                'user_id': fake.random_element(elements=user_ids),
            })
        
        # Check that posts are distributed among users
        user_post_counts = defaultdict(int)
        for post in posts:
            user_post_counts[post['user_id']] += 1
        
        # All users should have at least one post (statistically)
        # With 100 posts and 5 users, each should have ~20 posts
        assert len(user_post_counts) >= 5, "All users should have posts"
        assert all(count > 0 for count in user_post_counts.values()), "Each user should have at least one post"
    
    def test_one_to_many_with_nulls(self, fake):
        """Test one-to-many with nullable foreign keys."""
        # Generate users
        users = [{'id': fake.uuid4()} for _ in range(10)]
        user_ids = [user['id'] for user in users]
        
        # Generate orders with some nullable user_ids
        orders = []
        for _ in range(50):
            # 80% chance of having a user_id
            user_id = fake.random_element(elements=user_ids) if fake.random.random() > 0.2 else None
            orders.append({
                'id': fake.uuid4(),
                'user_id': user_id,
            })
        
        # Verify non-null foreign keys are valid
        valid_user_ids = set(user_ids)
        for order in orders:
            if order['user_id'] is not None:
                assert order['user_id'] in valid_user_ids, "Non-null foreign key should be valid"


# ============================================================================
# MANY-TO-MANY RELATIONSHIP TESTS
# ============================================================================

class TestManyToMany:
    """Test many-to-many relationships."""
    
    def test_junction_table(self, fake):
        """Test many-to-many through junction table."""
        # Generate students
        students = [{'id': fake.uuid4(), 'name': fake.name()} for _ in range(10)]
        student_ids = [s['id'] for s in students]
        
        # Generate courses
        courses = [{'id': fake.uuid4(), 'title': fake.catch_phrase()} for _ in range(5)]
        course_ids = [c['id'] for c in courses]
        
        # Generate enrollments (junction table)
        enrollments = []
        for _ in range(30):
            enrollments.append({
                'student_id': fake.random_element(elements=student_ids),
                'course_id': fake.random_element(elements=course_ids),
            })
        
        # Verify all enrollments reference valid students and courses
        for enrollment in enrollments:
            assert enrollment['student_id'] in student_ids, "Student ID should be valid"
            assert enrollment['course_id'] in course_ids, "Course ID should be valid"
    
    def test_many_to_many_uniqueness(self, fake):
        """Test unique combinations in many-to-many."""
        students = [{'id': fake.uuid4()} for _ in range(10)]
        student_ids = [s['id'] for s in students]
        
        courses = [{'id': fake.uuid4()} for _ in range(5)]
        course_ids = [c['id'] for c in courses]
        
        # Generate unique enrollments
        enrollments = set()
        attempts = 0
        max_attempts = 100
        
        while len(enrollments) < 30 and attempts < max_attempts:
            student_id = fake.random_element(elements=student_ids)
            course_id = fake.random_element(elements=course_ids)
            enrollments.add((student_id, course_id))
            attempts += 1
        
        # Should have unique pairs
        assert len(enrollments) >= 25, "Should generate multiple unique enrollments"


# ============================================================================
# REFERENTIAL INTEGRITY TESTS
# ============================================================================

class TestReferentialIntegrity:
    """Test referential integrity constraints."""
    
    def test_cascade_relationships(self, fake):
        """Test cascading relationships (country -> state -> city)."""
        # Generate countries
        countries = [{'id': fake.uuid4(), 'name': fake.country()} for _ in range(3)]
        country_ids = [c['id'] for c in countries]
        
        # Generate states referencing countries
        states = []
        for _ in range(15):
            states.append({
                'id': fake.uuid4(),
                'country_id': fake.random_element(elements=country_ids),
                'name': fake.state(),
            })
        
        state_ids = [s['id'] for s in states]
        
        # Generate cities referencing states
        cities = []
        for _ in range(50):
            cities.append({
                'id': fake.uuid4(),
                'state_id': fake.random_element(elements=state_ids),
                'name': fake.city(),
            })
        
        # Verify cascading integrity
        for state in states:
            assert state['country_id'] in country_ids, "State should reference valid country"
        
        for city in cities:
            assert city['state_id'] in state_ids, "City should reference valid state"
    
    def test_self_referencing_relationship(self, fake):
        """Test self-referencing relationships (employees with managers)."""
        # Generate employees
        employees = []
        for _ in range(20):
            employees.append({
                'id': fake.uuid4(),
                'name': fake.name(),
                'manager_id': None,  # Will be set later
            })
        
        employee_ids = [e['id'] for e in employees]
        
        # Assign managers (self-reference)
        for i, employee in enumerate(employees):
            # First 5 employees have no manager (executives)
            if i >= 5:
                # Pick a manager from previous employees
                employee['manager_id'] = fake.random_element(elements=employee_ids[:i])
        
        # Verify referential integrity
        for employee in employees:
            if employee['manager_id'] is not None:
                assert employee['manager_id'] in employee_ids, "Manager should be valid employee"
    
    def test_composite_foreign_keys(self, fake):
        """Test composite foreign key relationships."""
        # Generate departments
        departments = []
        for dept_id in range(1, 6):
            departments.append({
                'dept_id': dept_id,
                'name': fake.company(),
            })
        
        # Generate projects with department reference
        projects = []
        for proj_id in range(1, 11):
            dept_id = fake.random_int(min=1, max=5)
            projects.append({
                'dept_id': dept_id,
                'proj_id': proj_id,
                'title': fake.catch_phrase(),
            })
        
        # Generate assignments with composite foreign key (dept_id, proj_id)
        assignments = []
        for _ in range(30):
            project = fake.random_element(elements=projects)
            assignments.append({
                'dept_id': project['dept_id'],
                'proj_id': project['proj_id'],
                'employee_name': fake.name(),
            })
        
        # Verify composite foreign keys
        project_keys = {(p['dept_id'], p['proj_id']) for p in projects}
        for assignment in assignments:
            key = (assignment['dept_id'], assignment['proj_id'])
            assert key in project_keys, "Assignment should reference valid project"


# ============================================================================
# HIERARCHICAL RELATIONSHIP TESTS
# ============================================================================

class TestHierarchicalRelationships:
    """Test hierarchical/tree relationships."""
    
    def test_tree_structure(self, fake):
        """Test tree structure (categories with parent categories)."""
        # Generate root categories
        categories = []
        for _ in range(5):
            categories.append({
                'id': fake.uuid4(),
                'name': fake.word(),
                'parent_id': None,
            })
        
        # Generate subcategories
        category_ids = [c['id'] for c in categories]
        for _ in range(20):
            categories.append({
                'id': fake.uuid4(),
                'name': fake.word(),
                'parent_id': fake.random_element(elements=category_ids),
            })
        
        # Update category_ids to include subcategories
        all_category_ids = [c['id'] for c in categories]
        
        # Verify parent_ids are valid
        for category in categories:
            if category['parent_id'] is not None:
                assert category['parent_id'] in all_category_ids, "Parent should be valid category"
    
    def test_no_circular_references(self, fake):
        """Test that relationships don't create circular references."""
        # Generate a simple hierarchy
        nodes = []
        for i in range(10):
            parent_id = None if i < 3 else fake.random_element(elements=[n['id'] for n in nodes[:i]])
            nodes.append({
                'id': fake.uuid4(),
                'parent_id': parent_id,
            })
        
        # Verify no node is its own ancestor (simplified check)
        for node in nodes:
            if node['parent_id'] is not None:
                assert node['id'] != node['parent_id'], "Node should not be its own parent"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
