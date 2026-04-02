from flask import current_app
from app.extensions import socketio
from app.events.connection import handle_connect, handle_disconnect, handle_join_user_room
from app.events.battle import (
    handle_roll_initiative, 
    handle_roll_dice, 
    handle_update_hp, 
    handle_undo_hp, 
    handle_unmark_finished, 
    handle_mark_finished, 
    handle_toggle_curtain
)

# Manually register events if they aren't being picked up
def register_with_logging(event, handler):
    def wrapped_handler(*args, **kwargs):
        user_id = current_user.id if current_user.is_authenticated else 'anonymous'
        current_app.logger.info(f'WS Event: {event} (User: {user_id}, SID: {request.sid})')
        return handler(*args, **kwargs)
    socketio.on_event(event, wrapped_handler)

from flask import request
from flask_login import current_user

register_with_logging('connect', handle_connect)
register_with_logging('disconnect', handle_disconnect)
register_with_logging('join_user_room', handle_join_user_room)
register_with_logging('roll_initiative', handle_roll_initiative)
register_with_logging('roll_dice', handle_roll_dice)
register_with_logging('update_hp', handle_update_hp)
register_with_logging('undo_hp', handle_undo_hp)
register_with_logging('unmark_finished', handle_unmark_finished)
register_with_logging('mark_finished', handle_mark_finished)
register_with_logging('toggle_curtain', handle_toggle_curtain)
