from node.telephony.asterisk_setup import check_asterisk_config

def test_asterisk_config():
    assert check_asterisk_config() is True
