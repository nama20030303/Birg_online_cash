"""Provider integration not implemented; no outbound transfers are made."""
class FaucetPayProvider:
    name = 'faucetpay'
    def __init__(self, *args, **kwargs):
        pass
    def send(self, withdrawal):
        raise NotImplementedError('Payout integration is not configured or implemented')
