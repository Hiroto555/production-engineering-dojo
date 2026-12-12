"""テスト用の代役。どの値にも「未確認」とだけ答える。"""

from unittest.mock import Mock

from fixed import EmailStatus


classify_email_verified = Mock(return_value=EmailStatus.UNVERIFIED)
