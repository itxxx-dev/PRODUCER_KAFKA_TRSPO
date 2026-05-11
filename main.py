import uuid

from confluent_kafka.admin import AdminClient
from confluent_kafka.cimpl import NewTopic
from quixstreams import Application

admin = AdminClient({"bootstrap.servers": "kafka:29092"})
topic1 = NewTopic("demo-request", num_partitions=1, replication_factor=1)
topic2 = NewTopic("demo-response", num_partitions=1, replication_factor=1)
topic_results = admin.create_topics([topic1, topic2])
cluster_metadata = admin.list_topics(timeout=10)
for topic in iter(cluster_metadata.topics.values()):
    print(f'{topic}')



app = Application(
    broker_address="kafka:29092",
    auto_offset_reset="latest"
)

while True:
    first_id = str(uuid.uuid4())
    msg_to_send = input("Enter message to send to Consumer:\nkeep in mind that first param - start of interval\nsecond param - end of interval\nthird param - starting number of threads\nfourth param - number of iterations thead+1)\n")
    with app.get_consumer() as consumer:
        consumer.subscribe(topics=["demo-response"])
        consumer.poll(0.1)

        with app.get_producer() as producer:
            producer.produce(
                topic="demo-request",
                key="ANYKEY",
                value=msg_to_send,
                headers={"correlation_id": first_id.encode("utf-8")}
            )
            print("Message sent to Consumer...(from PRODUCER)")

        print("Waiting for response...(from CONSUMER)")
        while True:
            correlation_id_to_check = None
            mediary_result = consumer.poll(3)
            if mediary_result == None:
                continue
            if mediary_result.error():
                print(f"Ошибка Кафки: {mediary_result.error()}")
                continue
            mediary_result_headers = dict(mediary_result.headers() or [])
            if "correlation_id" in mediary_result_headers:
                correlation_id_to_check = mediary_result_headers["correlation_id"].decode("utf-8")
                if correlation_id_to_check != first_id:
                    print("Correlation ID does not match. Ignoring message.")
                    continue
                else:
                    print("Correlation ID matches. Processing message.")
                    result = mediary_result.value().decode("utf-8")
                    print(result)
                    break
                    #l





