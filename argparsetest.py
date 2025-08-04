import argparse
import re

parser = argparse.ArgumentParser()

def parse_connection(value):
    conn = re.search(r'^([^@]+)@([^:]+)(?::(\d+))?$', value) #^([^@]+)@([^:]+)(?::(\d+))?$)
    if not conn:
        raise argparse.ArgumentTypeError(f"Invalid connection string: {value}")
    return conn.group(1), conn.group(2), conn.group(3)
        # user, host, port = 

        # return {'user':user, 'host':host, 'port':port}

parser.add_argument('connection', type=parse_connection)
args = parser.parse_args()
print(args)

# args = parser.parse_args()
# print(args.port)