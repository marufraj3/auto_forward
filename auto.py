import asyncio
from telethon import TelegramClient, events

# =====================
# User accounts setup
accounts = [
    {
        "session": "user1_session",
        "api_id": 26081710,
        "api_hash": "718eb5059ac9a8e86e7c7b5b3a9f1868"
    }
]

# =====================
# Source & target mapping
# Format: (source_group_id, source_user/bot numeric ID, target_group_id, client_index)
mappings = [
    (-1002753798113, 8105890397, -1002753798113, 0),  # client1 handles this
    (-1002760031271, 8039638482, -1002760031271, 0),  # client2 handles this
    (-1002765747526, 8096755286, -1002765747526, 0),  # client3 handles this
    (-1003040121006, 8096755286, -1003040121006, 0),  # client4 handles this


]

forward_delay = 2  # seconds delay to avoid ban
processed_messages = set()

# =====================
# Initialize clients
clients = []
for acc in accounts:
    client = TelegramClient(acc["session"], acc["api_id"], acc["api_hash"])
    clients.append(client)

# =====================
# Generic event handler
def create_forward_handler(source_group, source_user_id, target_group, client):
    @client.on(events.NewMessage(chats=source_group))
    async def handler(event):
        msg = event.message
        msg_id = msg.id

        if msg_id in processed_messages:
            return
        if msg.sender_id != source_user_id:
            return

        processed_messages.add(msg_id)

        try:
            if msg.media:
                await client.send_file(target_group, msg.media, caption=msg.text or "")
            else:
                await client.send_message(target_group, msg.text)
            print(f"✅ Forwarded message {msg_id} from {source_user_id} to {target_group}")
            await asyncio.sleep(forward_delay)
        except Exception as e:
            print(f"❌ Error forwarding message {msg_id}: {e}")

# =====================
# Attach handlers for all mappings
for source_group, source_user_id, target_group, client_index in mappings:
    create_forward_handler(source_group, source_user_id, target_group, clients[client_index])

# =====================
print("📡 Multi-account, multi-group auto-forward bot starting...")

# Start all clients and run concurrently
for client in clients:
    client.start()

tasks = [asyncio.ensure_future(client.run_until_disconnected()) for client in clients]
asyncio.get_event_loop().run_until_complete(asyncio.gather(*tasks))
