"""Per-route upload caps above the app-wide MAX_CONTENT_LENGTH."""
import re

from flask import current_app, request

_NOVEL_PDF = re.compile(r'^/mock-jamb/novels/[^/]+/pdf$')


def raise_upload_limit():
    """Let the novel PDF upload be up to NOVEL_PDF_MAX_MB (a before_request
    hook that must run before anything reads request.form or .files)."""
    if request.method == 'POST' and _NOVEL_PDF.match(request.path or ''):
        mb = current_app.config.get('NOVEL_PDF_MAX_MB') or 80
        request.max_content_length = int(mb) * 1024 * 1024
