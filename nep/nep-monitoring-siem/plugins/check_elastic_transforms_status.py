#!/usr/bin/python3
####################################################
# Copyright Wuerth-Phoenix                         #
# This script can be distributed under GPL License #
# Author: CIMA                                     #
####################################################

# This script will retrieve information about Elasticsearch Transforms from Elastic and send each transform status to a Tornado Webhook

import argparse
import logging
import json
import requests
import sys

headers = {"Content-Type": "application/json"}
cert_path = "/neteye/local/elasticsearch/conf/monitoring-certs/certs/"
cert_file = "NetEyeElasticCheck.crt.pem"
key_file = "private/NetEyeElasticCheck.key.pem"
system_ca_bundle = "/etc/pki/tls/certs/ca-bundle.crt"

elasticsearch_url = "https://elasticsearch.neteyelocal:9200"
tornado_url = "https://httpd.neteyelocal/tornado/webhook/event/"

OK_CODE = 0
WARNING_CODE = 1
CRITICAL_CODE = 2
UNKNOWN_CODE = 3

# region Custom Functions
# Empty
# endregion

### MAIN ####
__version__ = "0.2.0"
__version_date__ = "2026-12-04"

# Arguments definition
parser = argparse.ArgumentParser(
    description="Check Elasticsearch Transforms status and send webhooks to Tornado"
)
parser.add_argument("-V", "--version", help="Show program version", action="store_true")
parser.add_argument("-v", "--verbose", help="Enable verbose mode", action="store_true")
parser.add_argument(
    "-c",
    "--check-interval",
    dest="CheckInterval",
    type=str,
    default="5m",
    help="Check interval time format s, m, h, d (default: %(default)s)",
)
# NOTE - Default webhook to be created nx_elastic_transforms
parser.add_argument(
    "-w",
    "--webhook",
    dest="Webhook",
    type=str,
    required=True,
    help="Webhook endpoint enabled in Tornado",
)
parser.add_argument(
    "-s",
    "--secret",
    dest="Secret",
    type=str,
    required=True,
    help="Webhook endpoint token secret in Tornado",
)

# Read arguments from command line
args = parser.parse_args()

if args.version:
    print(__version__)
if args.verbose:
    logging.basicConfig(level=logging.DEBUG)
else:
    logging.basicConfig(level=logging.INFO)

# Set parameters
logger = logging.getLogger()
webhook = args.Webhook
secret = args.Secret
CHECK_INTERVAL = args.CheckInterval
TOT_WEBHOOKS = 0
FROM = 0
SIZE = 100
message = ""

transforms = []

# Tornado expects the webhook token as the "token" query parameter.
tornado_session = requests.Session()
tornado_session.params = {"token": secret}

try:
    # This allows to perform a batch operation and retrieve all transforms since default size allowed is 100
    while True:
        response = requests.get(
            f"{elasticsearch_url}/_transform/_stats?size={SIZE}&from={FROM}",
            cert=(f"{cert_path}{cert_file}", f"{cert_path}{key_file}"),
            verify=system_ca_bundle,
            timeout=120,
        )

        if response.status_code != 200:
            print("UNKNOWN - Error while connecting to Elasticsearch")
            sys.exit(UNKNOWN_CODE)

        logging.debug("Connection succeeded")

        # Parse response
        batch_transforms = response.json().get("transforms", [])
        # If no more results, break the loop
        if not batch_transforms:
            break

        # Add current batch to the main transforms list
        transforms.extend(batch_transforms)

        # Update pagination index
        FROM += SIZE

    # A successful Elasticsearch response with no transforms is a valid result.
    if not transforms:
        print(
            "OK - No Transform found, no webhook sent to Tornado| 'TotalWebhooks'=0;;;0;"
        )
        sys.exit(OK_CODE)

    for t in transforms:
        # Send data to Tornado
        # The collector on :8080 is HTTP-only; use the HTTPS Apache reverse proxy.
        request = tornado_session.post(
            f"{tornado_url}{webhook}",
            data=json.dumps(t),
            headers=headers,
            verify=system_ca_bundle,
        )
        if request.status_code == 200:
            logging.debug(f"Webhook for {t['id']} sent to Tornado")
            TOT_WEBHOOKS += 1
        else:
            logging.debug(
                f"Error: Failed sending event to Tornado webhook for {t['id']}. Status Code: {request.status_code}.\n{request.content}"
            )
            print(
                f"CRITICAL - Tornado webhook error. Status Code: {request.status_code}.<br>{request.content}"
            )
            sys.exit(CRITICAL_CODE)

    message = f"OK - {str(TOT_WEBHOOKS)} webhooks have been sent to Tornado| 'TotalWebhooks'={str(TOT_WEBHOOKS)};;;0;"
    print(message)
    sys.exit(OK_CODE)
except Exception as e:
    logging.debug(
        f"Error: An error occurred while performing operation on Elasticsearch:<br>{e}"
    )
    print(f"CRITICAL - Elasticsearch API Error: {e}")
    sys.exit(CRITICAL_CODE)
