import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/sids_dell/forest_scouting_ws/install/forest_scouting_core'
