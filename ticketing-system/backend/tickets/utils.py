from .models import TicketHistory


def log_ticket_action(ticket, user, action, field_name=None, old_value=None, new_value=None):
    TicketHistory.objects.create(
        ticket=ticket,
        user=user,
        action=action,
        field_name=field_name,
        old_value=old_value,
        new_value=new_value,
    )
