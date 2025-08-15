from django.contrib.auth.mixins import UserPassesTestMixin

class IsResearcher(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.systemrole_set.filter(name='Chercheur').exists()

class IsOwnerOrCollaborator(UserPassesTestMixin):
    def test_func(self):
        obj = self.get_object()
        if hasattr(obj, 'project'):
            project = obj.project
        else:
            project = obj
        
        if project.creator == self.request.user:
            return True
            
        return project.collaboration_set.filter(
            user=self.request.user, 
            is_approved=True
        ).exists()