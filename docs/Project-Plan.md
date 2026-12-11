X:

Title: Kế hoạch cuối cùng — Topic 19: Container Resource-Isolation Stress Lab

Who, đây là bản kế hoạch chốt để nhóm dùng làm **source of truth** cho implementation, phân công, kiểm thử và báo cáo. Tôi đặt yêu cầu rubric lên trước, sau đó mới thiết kế các hạng mục để từng yêu cầu đều có implementation và evidence tương ứng.

**Quyết định phạm vi:** Ubuntu 24.04, Python, Docker Compose, cgroup v2, nhóm 4 thành viên, mức Balanced. Không mở rộng thành distributed system hoặc dashboard phức tạp.

# **PHẦN I — RUBRIC VÀ YÊU CẦU PHẢI ĐẠT**

### **1\. Rubric chấm điểm**

Theo phần rubric đã được trích xuất trong quá trình đọc tài liệu trước đó, các tiêu chí và trọng số được ghi nhận như sau:

| Tiêu chí | Trọng số | Bằng chứng nhóm cần chuẩn bị |
| ----- | ----- | ----- |
| System Design & OS Reasoning | 20% | Architecture, kernel/user-space boundary, namespaces, cgroups, virtualization |
| Implementation Correctness | 20% | Workloads chạy đúng, resource controls hoạt động, controller và cleanup |
| Fault / Adversarial Evaluation | 15% | Resource-denial scenarios, controlled baseline failure, negative tests |
| Observability & Evidence | 15% | Host metrics, per-container metrics, cgroup snapshots, logs, graphs |
| Performance & Overhead | 10% | Latency, throughput, CPU/memory usage, collector overhead |
| Safety & Isolation Discipline | 10% | Resource caps, timeout, failsafe, cleanup, không gây ảnh hưởng host |
| Reproducibility & Oral Defense | 10% | Reproduce trên VM sạch, configuration fingerprint, thành viên giải thích được cơ chế OS |

Lưu ý về nguồn: đây là trọng số đã được trích xuất ở lượt làm việc trước, chưa thể đối chiếu trực tiếp lại với bản OS\_Topics.pdf gốc trong lượt này. Hãy xem đây là rubric working baseline, không phải bản trích dẫn PDF đã xác minh lại.

### **2\. Yêu cầu nội dung Topic 19**

Theo nội dung Topic 19 đã được tổng hợp trước đó, project cần thể hiện:

1. Tạo ít nhất 3 workloads.  
2. Thu thập metrics ở cả host và từng container.  
3. Demonstrate interference trên ít nhất 2 resource channels.  
4. Áp dụng resource controls để hạn chế interference.  
5. Giải thích containers cô lập phần nào và chia sẻ phần nào với host.  
6. Có controlled baseline failure với trace/state evidence để giải thích nguyên nhân.

Stretch goal đã được ghi nhận: so sánh container isolation với VM isolation trên ít nhất một khía cạnh.

Đã dán markdown (2).md  
Đã dán markdown (2).md

### **3\. Minimum acceptance gates**

Để tránh nhầm giữa yêu cầu nội dung và mục tiêu mở rộng, nhóm sử dụng các gate sau:

| Gate | Điều kiện nghiệm thu |
| ----- | ----- |
| G1 — Environment | Ubuntu, Docker và cgroup v2 hoạt động đúng |
| G2 — Workloads | Có ít nhất 3 workloads riêng biệt, chạy được |
| G3 — Monitoring | Đọc được host metrics và per-container metrics |
| G4 — Interference | Tái hiện interference ở ít nhất 2 resource channels |
| G5 — Resource control | Có thể áp dụng và kiểm chứng kernel enforcement |
| G6 — Baseline failure | Có ít nhất một controlled baseline failure, kèm trace/state evidence |
| G7 — Isolation analysis | Giải thích namespace, cgroup, shared kernel và VM boundary |
| G8 — Reproducibility | Có thể chạy lại experiment theo cấu hình đã ghi nhận |
| G9 — Safety | Có timeout, hard caps, failsafe và cleanup |

**Điểm quan trọng:** G6 là gate độc lập. Chỉ chứng minh stressor chạy và latency tăng chưa đủ; phải định nghĩa failure, đo được failure và có evidence giải thích nguyên nhân.

## **PHẦN II — THIẾT KẾ PROJECT CUỐI CÙNG**

### **4\. Project scope**

### **Container Resource-Isolation Stress Lab**

Một lab đo lường và kiểm thử khả năng cô lập tài nguyên của Linux containers.

[Solaris to Linux Migration 2017](https://images.openai.com/static-rsc-4/GidwLJl9YH9fS-3G62H6cA0nUofzZnqXcyWvQKJwVdl-X2q5EdkM2OoexoSpG0PSqHKybYIJmNp872V8E9BPTC7tXGEFMH38MjJuoYcRA2OlzUkHsiYkHl7qwjhGlIC2BGdG-MYx2YhNZGbzMdFZ9Rlkb7YXSH8bXPjbSsPcxjI?purpose=inline)  
[brendangregg.com](https://www.brendangregg.com/blog/2017-09-05/solaris-to-linux-2017.html?utm_source=chatgpt.com)

**Mục tiêu**

Chứng minh bằng thực nghiệm cách Linux kernel quản lý CPU và memory giữa các containers, cách resource-denial workload gây ảnh hưởng đến Protected Service, và mức độ cải thiện sau khi áp dụng resource controls.

**Phạm vi chính**

* 3 containers.  
* 2 resource channels bắt buộc: CPU và Memory.  
* Docker Compose \+ Python.  
* cgroup v2 metrics.  
* Controlled baseline failure và recovery.  
* Container vs VM isolation analysis.

### **5\. Architecture**

**Experiment Controller — Python**

Setup · Run · Monitor · Stop · Cleanup

**Container A**

Protected Service

HTTP

**Container B**

Normal Workload

Background job

**Container C**

Resource-Denial Adversary

Stressor

**Linux Kernel — cgroup v2 \+ namespaces**

CPU · Memory · PID · Resource accounting

**Monitoring & Evidence Collector**

Host metrics · Container metrics · CSV/JSON · Analysis

#### **5.1. Vai trò từng container**

| Container | Vai trò | Workload |
| ----- | ----- | ----- |
| A — Protected Service | Dịch vụ cần bảo vệ | Python HTTP API |
| B — Normal Workload | Công việc nền bình thường | SHA-256 computation hoặc bounded background job |
| C — Resource-Denial Adversary | Tạo resource pressure | CPU stress, memory stress |

Python là control plane và measurement layer. Docker cấu hình container và cgroup. **Linux kernel mới là thành phần thực thi resource enforcement.**

#### **5.2. Phân chia user space và kernel space**

| Thành phần | Chức năng |
| ----- | ----- |
| Python Controller | Điều phối experiment |
| Docker Engine | Tạo containers và cấu hình resource constraints |
| Linux namespaces | Cô lập process, mount, network và các namespace liên quan |
| Linux cgroup v2 | Accounting và enforcement resource limits |
| Kernel scheduler | Quản lý CPU scheduling và CPU bandwidth |
| Memory subsystem | Quản lý memory accounting, reclaim và OOM |
| Collector | Đọc metrics từ `/proc`, `/sys/fs/cgroup` |

#### **5.3. Isolation boundary: Container vs VM**

| Khía cạnh | Container | VM |
| ----- | ----- | ----- |
| Kernel | Chia sẻ host kernel | Guest kernel riêng |
| Isolation mechanism | Namespaces \+ cgroups \+ security controls | Hypervisor \+ virtual hardware |
| Resource control | cgroup controllers | Hypervisor/VM resource allocation |
| Kernel attack surface | Chia sẻ kernel | Có boundary hypervisor/guest kernel |
| Overhead | Thường thấp hơn | Thường cao hơn |

Report bắt buộc có phần phân tích vì sao container không phải security boundary tuyệt đối: containers vẫn chia sẻ kernel với host.

VM comparison thực nghiệm là stretch goal, không được để nó làm chậm MVP.

## **PHẦN III — WORKLOADS, EXPERIMENTS VÀ FAILURE CRITERIA**

### **6\. Workload implementation**

| Workload | Implementation | Mục tiêu |
| ----- | ----- | ----- |
| Protected Service | FastAPI hoặc aiohttp | Đo latency và throughput |
| Normal Workload | Python bounded CPU/background job | Đại diện workload bình thường |
| CPU Stressor | stress-ng hoặc Python bounded CPU loop | CPU resource pressure |
| Memory Stressor | stress-ng bounded memory allocation | Memory pressure |

Stressor không được phép gây áp lực vô hạn lên host. Tất cả phải có timeout, resource cap ở cấp lab và cơ chế dừng.

### **7\. Experiment matrix**

Đây là bộ experiment chính thức của project.

| ID | Scenario | Resource control | Kết quả cần chứng minh |
| ----- | ----- | ----- | ----- |
| EXP-01 | Normal baseline | Không stressor | SLO và baseline metrics |
| EXP-02 | CPU uncontrolled | Không áp quota riêng cho adversary | Controlled baseline failure |
| EXP-03 | Memory uncontrolled | Không áp memory limit riêng cho adversary, nhưng vẫn có host safety cap | Memory pressure và ảnh hưởng service |
| EXP-04 | Combined pressure | Chạy CPU \+ Memory stress | Cross-channel interference |
| EXP-05 | CPU \+ Memory controlled | Áp CPU quota và memory limit | Kernel enforcement và recovery |

**Thứ tự thực hiện:** EXP-01 → EXP-02 → EXP-05 → EXP-03 → EXP-04.

Lý do: phải chứng minh được baseline và CPU recovery trước, rồi mới mở rộng sang memory và combined pressure.

### **8\. SLO và controlled baseline failure**

Đây là phần phải làm rõ nhất để đáp ứng G6.

#### **8.1. SLO derivation**

Không hardcode `p95 < 50ms` hoặc `throughput > 100 rps` trước khi đo.

Quy trình:

1. Chạy Protected Service độc lập với request rate cố định.  
2. Thực hiện tối thiểu 3 baseline runs.  
3. Ghi p50, p95, p99 và throughput.  
4. Chốt SLO từ baseline và yêu cầu service.  
5. Lưu SLO vào `docs/SLO.md`, có version.

#### **8.2. Định nghĩa kết quả**

| Trạng thái | Điều kiện |
| ----- | ----- |
| Baseline PASS | Protected Service đáp ứng SLO |
| Uncontrolled FAIL | Resource-denial workload tạo pressure và làm service vi phạm SLO |
| Controlled PASS | Kernel enforcement được xác minh và service đạt lại SLO hoặc đạt mức recovery đã định nghĩa |

#### **8.3. Evidence bắt buộc cho CPU baseline failure**

* Latency CSV của Protected Service.  
* Throughput.  
* CPU usage của host và từng container.  
* `cpu.stat` trước và sau experiment.  
* Host load và process state.  
* Experiment configuration.  
* Timestamp và experiment ID.

#### **8.4. Evidence bắt buộc cho controlled recovery**

* Cấu hình `cpu.max` hoặc Docker CPU quota.  
* `cpu.stat`, bao gồm `nr_throttled` và `throttled_usec`.  
* Latency/throughput trước và sau khi áp limit.  
* So sánh baseline, uncontrolled và controlled.

Không được coi `nr_throttled > 0` là bằng chứng duy nhất rằng Protected Service đã được bảo vệ. Phải kết hợp configuration, kernel evidence và service outcome.

### **9\. Failure classification**

| Failure type | OS-level evidence | Cách diễn giải |
| ----- | ----- | ----- |
| CPU contention | CPU usage, runnable tasks, host load và latency | Các workloads cạnh tranh CPU |
| CPU throttling | `cpu.stat: nr_throttled`, `throttled_usec` | Cgroup bị giới hạn CPU bandwidth |
| Memory pressure/reclaim | `memory.current`, `memory.events`, `memory.stat` | Memory pressure và reclaim |
| OOM kill | `memory.events: oom_kill` | Có process bị OOM killer xử lý trong cgroup |
| PID exhaustion | `pids.current`, `pids.max`, fork error | Cgroup đạt PID limit |

Hai lưu ý kỹ thuật:

* `nr_throttled = 0` không loại trừ CPU contention.  
* `pgmajfault` tăng không tự động chứng minh cgroup đã chạm `memory.max`.

Phân tích phải dùng nhiều nguồn evidence, không suy luận từ một counter duy nhất.

## **PHẦN IV — MONITORING VÀ DATA CONTRACT**

### **10\. Metrics collection**

#### **Host-level metrics**

| Metric | Nguồn |
| ----- | ----- |
| CPU usage | `/proc/stat` |
| Memory available/used | `/proc/meminfo` |
| Load average | `/proc/loadavg` |
| Process information | `/proc` |
| Disk I/O | `/proc/diskstats` hoặc iostat |

#### **Container-level metrics**

| Metric | cgroup v2 file |
| ----- | ----- |
| CPU accounting | `cpu.stat` |
| CPU limit | `cpu.max` |
| Current memory | `memory.current` |
| Memory hard limit | `memory.max` |
| Memory events | `memory.events` |
| Memory breakdown | `memory.stat` |
| PID usage | `pids.current` |
| PID limit | `pids.max` |
| I/O accounting | `io.stat` |

#### **10.1. Cgroup path resolution**

Không hardcode:

```
/sys/fs/cgroup/docker/<container-id>/
```

Cần resolve theo container ID:

1. Lấy host PID từ Docker Inspect.  
2. Đọc `/proc/<PID>/cgroup`.  
3. Xác định unified cgroup path.  
4. Resolve với cgroup2 mount point.  
5. Xác minh file tồn tại và thuộc đúng container.

#### **10.2. Sampling và overhead**

* Sampling interval mặc định: 1 giây.  
* Collector phải có timestamp.  
* Đo overhead của collector trước benchmark chính.  
* Ghi CPU usage của collector.  
* Nếu overhead đáng kể, giảm tần suất sampling hoặc số metrics.

Mục tiêu `<2% CPU` chỉ là target engineering để đánh giá, không phải kết quả đã xác minh.

### **11\. Experiment data schema**

Mọi record cần có các trường định danh:

```
{
  "experiment_id": "EXP-02-R01",
  "scenario": "cpu_uncontrolled",
  "timestamp": "ISO-8601",
  "container_id": "docker-container-id",
  "container_role": "resource_denial_adversary",
  "metric_name": "cpu_usage",
  "metric_value": 0,
  "unit": "percentage",
  "config_hash": "sha256",
  "host_cpu_count": 0,
  "host_memory_bytes": 0,
  "kernel_version": "recorded-at-runtime",
  "docker_version": "recorded-at-runtime"
}
```

Đây là schema minh họa. Khi triển khai, phải chốt một schema thống nhất giữa controller, collector và analysis.

Cấu hình experiment phải lưu riêng, không chỉ dựa vào CSV. Dùng configuration fingerprint để tránh so sánh những lần chạy có cấu hình khác nhau.

## **PHẦN V — INTERFACE, INVARIANTS VÀ TESTS**

### **12\. Interface contract**

Chốt API của controller ngay từ đầu.

```
from dataclasses import dataclass
from pathlib import Path
from typing import Literal


@dataclass
class ExperimentConfig:
    experiment_id: str
    scenario: str
    duration_seconds: int
    sampling_interval_seconds: float
    config_path: Path


@dataclass
class SetupResult:
    experiment_id: str
    container_ids: list[str]
    status: Literal["ready", "failed"]


@dataclass
class ExperimentResult:
    experiment_id: str
    status: Literal["completed", "failed", "timed_out"]
    metrics_path: Path
    started_at: str
    finished_at: str


@dataclass
class CleanupResult:
    experiment_id: str
    stopped_containers: list[str]
    leftover_containers: list[str]
    leftover_cgroup_paths: list[str]
    cleanup_success: bool


class ExperimentController:

    def setup(self, config: ExperimentConfig) -> SetupResult:
        raise NotImplementedError

    def run(self) -> ExperimentResult:
        raise NotImplementedError

    def cleanup(self) -> CleanupResult:
        raise NotImplementedError
```

`NotImplementedError` chỉ được phép trong skeleton giai đoạn đầu. Không được xuất hiện trong production implementation khi nghiệm thu cuối.

### **13\. Invariants**

| ID | Invariant | Test |
| ----- | ----- | ----- |
| INV-01 | Stressor không vượt safety caps của lab | Kiểm tra resource limits |
| INV-02 | Protected Service tiếp tục hoạt động hoặc failure được ghi nhận rõ ràng | HTTP health check trong stress |
| INV-03 | Experiment luôn có timeout và cleanup | Timeout/cleanup test |
| INV-04 | Metrics gắn với experiment ID và container ID | Schema validation |
| INV-05 | Không so sánh experiment khác config mà không ghi nhận khác biệt | Config fingerprint test |
| INV-06 | Container OOM không được nhầm với host OOM | Kiểm tra `memory.events` và host memory evidence |

#### **INV-02 cần kiểm tra thực tế**

Không chỉ kiểm tra container có trạng thái `running`.

Phải thực hiện HTTP request tới Protected Service trong suốt thời gian stress để xác định:

* Endpoint có phản hồi không.  
* HTTP status có hợp lệ không.  
* Latency có vượt SLO không.  
* Service có restart hoặc crash không.

### **14\. Negative tests**

Bắt buộc có ít nhất một adversarial/negative test có ý nghĩa rõ ràng trong evaluation.

Đề xuất:

| Test | Giả định cần kiểm tra | Kết quả |
| ----- | ----- | ----- |
| NT-01 | CPU quota bảo vệ hoàn toàn Protected Service | Tạo memory pressure nhẹ và kiểm tra latency còn bị ảnh hưởng không |
| NT-02 — Stretch | Memory limit của một cgroup ngăn mọi ảnh hưởng liên quan page cache | Kiểm tra page cache/reclaim behavior và ghi nhận giới hạn isolation |

Không đặt trước kết quả của negative test. Mục tiêu là kiểm tra và có thể bác bỏ giả định, không phải ép test phải FAIL.

## **PHẦN VI — REPOSITORY VÀ PHÂN CÔNG**

### **15\. Repository structure**

```
topic19-container-isolation/
├── config/
│   ├── experiments.yaml
│   └── resource_limits.yaml
│
├── workloads/
│   ├── protected_service/
│   │   ├── app.py
│   │   └── Dockerfile
│   ├── normal_job/
│   │   ├── job.py
│   │   └── Dockerfile
│   └── stressor/
│       ├── cpu.py
│       ├── memory.py
│       └── Dockerfile
│
├── controller/
│   ├── experiment.py
│   ├── config.py
│   └── cleanup.py
│
├── monitoring/
│   ├── host_collector.py
│   ├── container_collector.py
│   └── cgroup_resolver.py
│
├── analysis/
│   ├── latency.py
│   ├── statistics.py
│   └── plots.py
│
├── tests/
│   ├── test_invariants.py
│   ├── test_cleanup.py
│   ├── test_schema.py
│   └── test_calibration.py
│
├── scripts/
│   ├── check_env.sh
│   ├── run_all.sh
│   └── check.sh
│
├── docs/
│   ├── PROJECT_PLAN.md
│   ├── SLO.md
│   ├── ARCHITECTURE.md
│   ├── ISOLATION_ANALYSIS.md
│   ├── EVALUATION.md
│   └── DEFINITION_OF_DONE.md
│
├── results/
│   ├── raw/
│   ├── processed/
│   └── figures/
│
├── docker-compose.yml
├── requirements.txt
└── README.md
```

### **16\. Phân công 4 thành viên**

| Member | Ownership | Deliverables |
| ----- | ----- | ----- |
| M1 | Infrastructure & Integration | Ubuntu VM, Docker, Compose, scripts, integration |
| M2 | Protected Service & SLO | HTTP service, load test, latency, SLO |
| M3 | Workloads & Adversarial Testing | Normal workload, CPU stressor, memory stressor |
| M4 | Monitoring, Resource Control & Evaluation | cgroup collector, controls, evidence, graphs, report evaluation |

**Shared ownership:** cả nhóm cùng review architecture, invariants, experiment results và oral defense.

Mỗi module có một owner chính, nhưng không có thành viên nào được miễn hiểu kernel/user-space boundary hoặc cơ chế isolation chung.

## **PHẦN VII — TIMELINE VÀ MILESTONE GATES**

### **17\. Roadmap 5 tuần**

| Tuần | Công việc chính | Gate |
| ----- | ----- | ----- |
| Week 1 | Environment, cgroup v2 verification, repo skeleton, architecture, interface contract | G1 |
| Week 2 | 3 workloads, Protected Service, collector skeleton, baseline calibration | G2 \+ G3 |
| Week 3 | CPU uncontrolled failure, CPU controlled recovery, memory experiments thử nghiệm | G4 \+ G5 \+ G6 cho CPU |
| Week 4 | Memory evaluation, combined pressure, negative test, overhead measurement, chính thức thu thập số liệu | G3–G9 |
| Week 5 | Clean VM reproduction, report, graphs, oral defense, stretch goal nếu còn thời gian | Final acceptance |

Week 3 phải bắt đầu chạy EXP-01 và EXP-02 để phát hiện sớm vấn đề calibration. Week 4 là thời điểm chốt experiment design và thu số liệu chính thức.

#### **17.1. Week 1 environment checklist**

```
# 1. Confirm Ubuntu
cat /etc/os-release

# 2. Confirm cgroup v2 filesystem
stat -fc %T /sys/fs/cgroup

# Expected: cgroup2fs

# 3. Confirm unified hierarchy
cat /proc/self/cgroup

# Expected: 0::/...

# 4. Inspect Docker cgroup configuration
docker info | grep -i -E 'Cgroup Driver|Cgroup Version'

# 5. Inspect Docker
docker version
docker compose version

# 6. Check host resources
nproc
free -h
```

Gate chỉ PASS khi nhóm xác minh được:

* Cgroup v2 được mount.  
* Docker đang sử dụng cgroup v2.  
* Cgroup driver được ghi nhận.  
* Có quyền đọc các cgroup metrics cần thiết.  
* Có thể áp dụng resource limits và đọc lại giá trị kernel.

Nếu không đạt cgroup v2, phải xử lý môi trường trước khi viết collector phụ thuộc cgroup v2.

#### **17.2. Milestone gates**

1. **M1 — Environment Ready**  
   3 containers khởi động được; cgroup v2 được xác minh; smoke test PASS.  
2. **M2 — Measurement Ready**  
   Protected Service hoạt động; baseline được đo; collector xuất đúng schema; calibration test PASS.  
3. **M3 — CPU Failure & Recovery**  
   CPU uncontrolled tạo controlled baseline failure; CPU control có kernel evidence; recovery được đo.  
4. **M4 — Multi-channel Evaluation**  
   Memory pressure và combined pressure được đánh giá; có failure classification và overhead measurement.  
5. **M5 — Final Reproduction**  
   Clean VM chạy lại được; report có evidence; mỗi thành viên trả lời được câu hỏi defense.

Nếu gate không đạt, không chuyển sang stretch work. Ưu tiên sửa MVP và bảo đảm evidence.

## **PHẦN VIII — REPORT VÀ ORAL DEFENSE**

### **18\. Cấu trúc báo cáo cuối**

1. Introduction & Problem Statement  
2. Topic 19 Requirements and Project Scope  
3. System Architecture  
4. OS Concepts: Namespaces, cgroups, Kernel/User Boundary  
5. Container vs VM Isolation  
6. Workload Design  
7. Monitoring and Measurement Methodology  
8. Experiment Design and SLO  
9. Controlled Baseline Failure  
10. Resource Controls and Recovery  
11. Failure Classification and Negative Tests  
12. Performance and Collector Overhead  
13. Safety, Limitations and Reproducibility  
14. Conclusion

Mỗi kết luận quan trọng phải trỏ được về experiment ID và evidence artifact.

### **19\. Oral defense**

Mỗi thành viên phải trả lời được ba câu cốt lõi:

1. Resource limit được kernel thực thi ở đâu, qua controller nào?  
2. Nếu limit không hoạt động, evidence nào chứng minh điều đó?  
3. Failure case nào đã được kiểm thử, và nó chứng minh hoặc bác bỏ invariant nào?

Ngoài ra:

* M1: Docker, cgroup v2, integration, reproducibility.  
* M2: HTTP service, latency, throughput, SLO derivation.  
* M3: Stressor, resource-denial model, bounded workload.  
* M4: cgroup metrics, collector correctness, resource controls, evidence analysis.

## **PHẦN IX — DEFINITION OF DONE**

### **20\. Final acceptance checklist**

**Final acceptance progress**

## **0/12**

**Rubric traceability**

Mỗi tiêu chí rubric có task, test và evidence tương ứng.

**Environment**

Ubuntu, Docker, cgroup v2 được xác minh.

**Workloads**

Có ít nhất 3 workloads hoạt động.

**Monitoring**

Có host metrics và per-container metrics.

**CPU channel**

Có CPU interference, controlled baseline failure và recovery evidence.

**Memory channel**

Có memory pressure, resource metrics và service impact analysis.

**Resource control**

Có configuration evidence và kernel enforcement evidence.

**Failure classification**

Phân biệt contention, throttling, reclaim, OOM và PID exhaustion.

**Safety**

Timeout, hard caps, failsafe và cleanup verification.

**Reproducibility**

Có config fingerprint và clean VM reproduction.

**Performance**

Có latency, throughput và collector overhead analysis.

**Oral defense**

Cả 4 thành viên giải thích được kernel mechanism và failure evidence.

Reset checklist

### **21\. Quyết định phạm vi cuối cùng**

| Hạng mục | Trạng thái |
| ----- | ----- |
| CPU interference \+ control | Core |
| Memory interference \+ control | Core |
| Controlled baseline failure | Core |
| Host \+ container monitoring | Core |
| Negative/adversarial evaluation | Core |
| Container vs VM isolation analysis | Core — lý thuyết |
| VM vs container thực nghiệm | Stretch |
| I/O isolation experiment | Stretch |
| PID exhaustion experiment | Stretch |
| Dashboard / Web UI | Out of scope |
| Distributed orchestration | Out of scope |

**Không thêm I/O, PID hoặc dashboard vào MVP nếu CPU và Memory chưa đạt acceptance gates.**

## **KẾT LUẬN CHỐT**

Kế hoạch cuối cùng được chốt theo nguyên tắc:

**Rubric → Requirement → Architecture → Implementation → Experiment → Evidence → Report → Oral Defense.**

Ba điều kiện quyết định chất lượng project:

1. **Phải tạo được controlled baseline failure:** chứng minh workload không được kiểm soát có thể gây ảnh hưởng đến Protected Service, với SLO và evidence rõ ràng.  
2. **Phải chứng minh kernel enforcement:** không chỉ đưa cấu hình Docker ra làm bằng chứng; phải đọc được cgroup v2 state và đối chiếu với service outcome.  
3. **Phải giải thích được giới hạn isolation:** container chia sẻ host kernel, resource controls không đồng nghĩa với bảo vệ tuyệt đối.

**COMPLETION STATUS:** Kế hoạch thiết kế đã chốt ở mức nội dung và phạm vi. Chưa triển khai code, chưa chạy experiment và chưa xác nhận các acceptance gates bằng kết quả thực tế.

Đã dán markdown (2).md  
Đã dán markdown (1).md  
Đã dán markdown (2).md  
