import logging
import os

from organizer.classifier import classify_mail
from utils import create_label, get_all_messages, get_labels_map

logger = logging.getLogger(__name__)

def job_classify_recent(service):
	"""Job that classifies recent emails based on the environment variable CLASSIFY_DAYS (defaulting to 30 days)"""
	try:
		days = int(os.getenv("CLASSIFY_DAYS", "30"))
		if days <= 0:
			raise ValueError("Days must be greater than zero")
	except ValueError as e:
		logger.error(f"Invalid CLASSIFY_DAYS: {e}")
		return
	query = f"newer_than:{days}d -label:Processed"

	messages = get_all_messages(service, query)

	if not messages:
		logger.info("No emails available.")
		return

	# Mapping of labels and creation of "Processed" if it doesn't exist
	labels_map = get_labels_map(service)
	if not labels_map.get("Processed"):
		create_label("Processed", "show", "labelHide", service, labels_map)

	# Process each message
	for msg in messages:
		try:
			full_msg = service.users().messages().get(userId='me', id=msg['id']).execute()
			mail_data = classify_mail(service, full_msg, labels_map)
			if mail_data:
				logger.info(f"Processed msg_id={msg['id']}: {mail_data['subject']} from {mail_data['sender']}")
		except Exception as e:
			logger.error(f"Error processing message {msg['id']}: {e}") 