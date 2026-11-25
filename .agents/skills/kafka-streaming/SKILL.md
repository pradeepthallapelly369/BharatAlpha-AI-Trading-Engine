---
name: kafka-streaming
description: Distributed event streaming and real-time data pipeline patterns with Apache Kafka. Covers topic partitioning, consumer group rebalancing, exactly-once semantics (EOS), schema registry (Avro/Protobuf), CDC with Debezium, and Kafka Connect.
metadata:
  origin: custom
---

# Kafka & Event Streaming (`kafka-streaming`)

Comprehensive guide for architecting, producing, consuming, and troubleshooting high-throughput real-time data pipelines using Apache Kafka.

---

## When to Activate

- Designing real-time event streaming architectures or Change Data Capture (CDC) pipelines.
- Configuring Kafka producers and consumers for fault tolerance and zero data loss.
- Implementing Exactly-Once Semantics (EOS) and idempotent processing.
- Managing Confluent Schema Registry schemas and evolution policies (Avro, Protobuf).
- Diagnosing consumer group lag, rebalancing storms, or partition hotspotting.

---

## Core Architecture Principles

- **Partitions as Units of Scalability**:
  - Each topic is split into partitions. Partitions are distributed across brokers.
  - **Ordering Guarantee**: Kafka guarantees strict total order **only within a single partition**, never across partitions.
  - **Partition Key**: Records with the same key are hashed to the same partition (`murmur2(key) % num_partitions`), ensuring per-entity in-order processing.
- **Consumer Groups & Parallelism**:
  - Maximum active consumers in a consumer group cannot exceed the number of partitions in the subscribed topic (excess consumers remain idle).
  - Rebalance occurs when consumers join, leave, or fail heartbeats (`max.poll.interval.ms`).

---

## Delivery Semantics & Exactly-Once (EOS)

| Semantic | Producer Config | Consumer Config | Failure Behavior |
| :--- | :--- | :--- | :--- |
| **At-Most-Once** | `acks=0` or `acks=1` | `enable.auto.commit=true` | May lose messages; zero duplicates |
| **At-Least-Once** | `acks=all`, `retries=MAX` | Commit offsets after processing | Zero data loss; potential duplicates |
| **Exactly-Once (EOS)** | `enable.idempotence=true`, `transactional.id` set | Read committed + downstream idempotency / DB transaction | Zero data loss; zero duplicates |

### 1. Robust Production-Grade Producer (At-Least-Once & Idempotent)
```python
from confluent_kafka import Producer


def delivery_report(err, msg):
    if err is not None:
        print(f"Message delivery failed: {err}")
    else:
        print(f"Message delivered to {msg.topic()} [{msg.partition()}] at offset {msg.offset()}")


conf = {
    "bootstrap.servers": "localhost:9092",
    "client.id": "order-service-producer",
    "acks": "all",  # Wait for full in-sync replica (ISR) acknowledgment
    "enable.idempotence": True,  # Assigns PID and sequence numbers to eliminate duplicates
    "retries": 10,
    "max.in.flight.requests.per.connection": 5,  # Preserves strict ordering with idempotence
    "compression.type": "snappy",  # High compression ratio with low CPU overhead
    "linger.ms": 20,  # Micro-batching for higher throughput
}

producer = Producer(conf)
producer.produce(
    topic="orders",
    key=b"customer_982",  # Key guarantees same partition
    value=b'{"order_id": 104, "amount": 89.50}',
    on_delivery=delivery_report,
)
producer.flush()
```

### 2. Reliable Consumer with Manual Offset Management
```python
from confluent_kafka import Consumer, KafkaError

conf = {
    "bootstrap.servers": "localhost:9092",
    "group.id": "order-analytics-group",
    "auto.offset.reset": "earliest",
    "enable.auto.commit": False,  # Manual commit ensures processing succeeds before committing!
}

consumer = Consumer(conf)
consumer.subscribe(["orders"])

try:
    while True:
        msg = consumer.poll(timeout=1.0)
        if msg is None:
            continue
        if msg.error():
            if msg.error().code() == KafkaError._PARTITION_EOF:
                continue
            else:
                print(f"Consumer error: {msg.error()}")
                break

        # Process record
        process_order(msg.value())

        # Commit offset synchronously only after processing completes
        consumer.commit(asynchronous=False)
finally:
    consumer.close()
```

---

## Schema Registry & Evolution

Enforces data contracts between producers and consumers using Apache Avro:

### Compatibility Types
- **BACKWARD (Default)**: New schema can read records written by the previous schema (delete fields, add optional fields with defaults). Consumers upgraded first.
- **FORWARD**: Previous schema can read records written by the new schema (add new fields, delete optional fields). Producers upgraded first.
- **FULL**: Backward and Forward compatible (can add/delete only optional fields with default values). Safe for zero-downtime rolling upgrades.

---

## Change Data Capture (CDC) with Debezium

Streams row-level database mutations directly into Kafka topics:
- Captures `INSERT`, `UPDATE`, and `DELETE` events from PostgreSQL WAL (Write-Ahead Log) or MySQL Binlog.
- Message payload contains `before` and `after` state, timestamp, and operation type (`c` = create, `u` = update, `d` = delete).
- Enables real-time synchronization between OLTP databases and OLAP Lakehouses without querying production tables.
