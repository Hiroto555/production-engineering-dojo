"""比較用の固定応答。入力に関係なく、空の台帳と「未判定」を返すだけ。"""

from unittest.mock import Mock

from fixed import Budget, Result


PENDING = Result("pending", Budget(100))
reserve = Mock(return_value=PENDING)
settle = Mock(return_value=PENDING)
