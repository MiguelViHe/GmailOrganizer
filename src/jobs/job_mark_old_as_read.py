import logging
import os

from utils import get_all_messages

logger = logging.getLogger(__name__)

def job_mark_old_as_read(service):
	"""Job that marks old emails as read based on the environment variables OLD_EMAIL_READ_DAYS and OLD_EMAIL_READ_CATEGORY (defaulting to 30 days and "Empleo_alertas")"""
	try:
		days = int(os.getenv("OLD_EMAIL_READ_DAYS", "30"))
		if days <= 0:
			raise ValueError("Days must be greater than zero")
	except ValueError as e:
		logger.error(f"Invalid OLD_EMAIL_READ_DAYS: {e}")
		return

	category = os.getenv("OLD_EMAIL_READ_CATEGORY", "Empleo_alertas").strip()
	if not category:
		logger.error("OLD_EMAIL_READ_CATEGORY cannot be empty")
		return
	
	query = f"older_than:{days}d label:Processed label:{category} is:unread"
	messages = get_all_messages(service, query)

	if not messages:
		logger.info("No emails older than 30 days to mark as read available.")
		return

	message_ids = [msg["id"] for msg in messages]

	try:
		service.users().messages().batchModify(
			userId="me",
			body={
				"ids": message_ids,
				"removeLabelIds": ["UNREAD"]
			}
		).execute()

		logger.info(f"Marked {len(message_ids)} messages as read using query: {query}")
	except Exception as e:
		logger.error(f"Error marking messages as read: {e}")