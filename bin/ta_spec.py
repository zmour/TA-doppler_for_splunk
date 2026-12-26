"""API description of this add-on, read by ta_core."""
ADDON = "TA-doppler_for_splunk"
ROOT = "ta_doppler_for_splunk"
STREAMS = {'doppler_activity': {'sourcetype': 'doppler:activity',
                      'spec': {'url': '{url}/v3/logs',
                               'headers': {'Authorization': 'Bearer {api_token}'},
                               'records': 'logs',
                               'time': 'created_at',
                               'id': 'id',
                               'order': 'desc',
                               'page': {'type': 'page',
                                        'param': 'page',
                                        'size_param': 'per_page',
                                        'size': 100}}}}
