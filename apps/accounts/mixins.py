from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class RoleRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    allowed_roles = ()

    def test_func(self):
        return self.request.user.role in self.allowed_roles or self.request.user.is_superuser


class MemberRequiredMixin(RoleRequiredMixin):
    allowed_roles = ("member",)


class TrainerRequiredMixin(RoleRequiredMixin):
    allowed_roles = ("trainer",)


class StaffRequiredMixin(RoleRequiredMixin):
    allowed_roles = ("trainer", "admin")