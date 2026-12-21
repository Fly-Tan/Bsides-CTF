query = {
    "limit": 50,
    "id": {"$type": "oid", "$value": process_oid},
    "taskId": {"$type": "oid", "$value": task_oid},
    "isTaskInProgress": False,
}
# subscription: processRequests
# second param: processReqsCounterFiltered
