import logging
import os

from utils import get_all_messages

logger = logging.getLogger(__name__)

def job_delete_old(service):
	"""Job that deletes old emails based on a query defined in the environment variables OLD_EMAIL_DELETE_DAYS and OLD_EMAIL_DELETE_CATEGORY (defaulting to 30 days and "Empleo_alertas")"""
	try:
		days = int(os.getenv("OLD_EMAIL_DELETE_DAYS", "30"))
		if days <= 0:
			raise ValueError("Days must be greater than zero")
	except ValueError as e:
		logger.error(f"Invalid OLD_EMAIL_DELETE_DAYS: {e}")
		return

	category = os.getenv("OLD_EMAIL_DELETE_CATEGORY", "Empleo_alertas").strip()
	if not category:
		logger.error("OLD_EMAIL_DELETE_CATEGORY cannot be empty")
		return

	query = f"older_than:{days}d label:Processed label:{category} is:read"
	
	 # Retrieve all matching messages using pagination
	try:
		messages = get_all_messages(service, query)
	except Exception as e:
		logger.error(f"Error retrieving messages: {e}")
		return

	if not messages:
		logger.info(f"No emails older than {days} days to delete available.")
		return

	# Move messages to trash
	deleted = 0
	errors = 0

	for message in messages:
		try:
			service.users().messages().trash(userId="me", id=message["id"]).execute()
			deleted += 1
		except Exception as e:
			errors += 1
			logger.error(f"Error moving message {message['id']} to trash: {e}")

	logger.info(
		f"Moved {deleted}/{len(messages)} messages to trash using query: {query}"
	)

	if errors:
		logger.warning(f"Failed to move {errors} messages to trash.")