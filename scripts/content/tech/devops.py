"""Docker, Kubernetes and CI/CD basics. Checked against the Docker and Kubernetes docs."""
from techlib import card, topic

DOCKER = topic(
    'docker', 'Docker', 'DevOps',
    'Images vs containers vs VMs, layers and caching, multi-stage builds, volumes, CMD vs ENTRYPOINT.',
    'PFS',
    [
        ('Ideas', [
            'An image is a read-only package of your app and what it needs. A container is a running instance of it.',
            'Containers share the host\'s kernel, so they\'re light and start fast. A VM brings its own operating system.',
            'What a container writes disappears with it. Keep data in volumes.',
        ]),
        ('Good images', [
            'Layers are cached in order: copy dependency files first, code last.',
            'Multi-stage: build with the full toolchain, ship only the result on a small base.',
            'Run as a non-root user, pin versions, and never put secrets in an image.',
        ]),
    ],
    [
        ('Layer', 'The change one instruction makes; reused if nothing above it changed.'),
        ('Volume vs bind mount', 'Managed by Docker · a folder of the host.'),
        ('EXPOSE vs -p', 'Documentation only · actually opens the port.'),
        ('COPY vs ADD', 'Use COPY; ADD also unpacks archives and fetches URLs.'),
        ('.dockerignore', 'Keeps node_modules, .git and secrets out of the build.'),
        ('Compose', 'Runs several containers together from one file.'),
        ('Registry', 'Where images are stored: Docker Hub, ECR.'),
        ('Tag vs digest', 'A tag can move to another image; a digest never does.'),
    ],
    [
        card('Container vs virtual machine?',
             'A VM runs a full guest operating system on virtual hardware: strong isolation, but heavy and slower to start. A container is an isolated process that shares the host\'s kernel, using namespaces to limit what it sees and cgroups to limit what it uses. Containers are lighter; VMs isolate better.'),
        card('How do you make a Docker build fast?',
             'Order the Dockerfile from what changes least to what changes most. Copy the dependency file and install first, then copy the source. A code change then reuses the cached dependency layer. Use .dockerignore to keep the build context small.'),
        card('What is a multi-stage build?',
             'Several FROM stages in one Dockerfile. The first has the JDK and Maven to build; the last copies only the jar onto a small runtime image. The result is smaller and has fewer tools for an attacker to use.',
             b=['FROM maven:… AS build → mvn package', 'FROM eclipse-temurin:21-jre → COPY --from=build target/app.jar', 'USER app → ENTRYPOINT ["java", "-jar", "app.jar"]']),
        card('CMD vs ENTRYPOINT?',
             'ENTRYPOINT is the program that always runs. CMD gives default arguments, which docker run can replace. Use the JSON form, ["java", "-jar", "app.jar"]: the shell form wraps your app in sh, so your app may never receive the stop signal and gets killed without cleaning up.'),
        card('Your container exits straight away. How do you debug it?',
             'A container lives as long as its main process. Check docker logs, then docker inspect for the exit code: 137 means it was killed (often out of memory), 143 that it was asked to stop, 1 is usually an app error. Then start it with a shell instead: docker run -it --entrypoint sh image.', co='SF'),
    ],
)

K8S = topic(
    'kubernetes', 'Kubernetes', 'DevOps',
    'Pods, Deployments, Services, probes, requests and limits, rolling updates, autoscaling, common errors.',
    'PF',
    [
        ('Idea', [
            'You describe the state you want; controllers keep making it true.',
            'Deployment → ReplicaSet → Pods. A Service gives changing pods one stable name.',
            'Control plane: API server, etcd (the data), scheduler, controllers. Each node runs a kubelet.',
        ]),
        ('Running safely', [
            'Startup probe: has it started? Liveness: restart if stuck. Readiness: send traffic or not.',
            'Requests are used to place a pod; limits cap it. Over the CPU limit: slowed. Over memory: can be killed.',
            'On shutdown a pod gets SIGTERM, then SIGKILL after 30 seconds by default.',
        ]),
    ],
    [
        ('Pod', 'One or more containers sharing an IP. The smallest unit.'),
        ('Deployment', 'Stateless apps, with rolling updates and rollback.'),
        ('StatefulSet', 'Stable names and storage: databases.'),
        ('DaemonSet', 'One pod per node: log collectors.'),
        ('Job / CronJob', 'Runs to completion · on a schedule.'),
        ('ConfigMap / Secret', 'Settings · sensitive values (only encoded by default, not encrypted).'),
        ('HPA', 'Changes the number of pods by CPU or other metrics.'),
        ('kubectl', 'get, describe, logs --previous, exec, rollout undo.'),
    ],
    [
        card('What is the difference between a Pod, a Deployment and a Service?',
             'A Pod runs your containers and can disappear at any time. A Deployment keeps the number of pods you asked for and handles updates and rollbacks. A Service gives those pods one stable name and address and spreads traffic over the ready ones.'),
        card('Liveness vs readiness vs startup probe?',
             'Readiness: if it fails, the pod stops receiving traffic but keeps running. Liveness: if it fails, the container is restarted. Startup: holds the other two back until a slow app has started. Never check the database in liveness: one database problem would restart every pod.'),
        card('Requests vs limits?',
             'Requests are what the scheduler reserves when choosing a node. Limits are the maximum. Above its CPU limit a container is throttled, so it gets slow. Above its memory limit it can be killed (OOMKilled). For Java, leave room beyond the heap for threads and metaspace.'),
        card('How does a rolling update work, and how do you avoid downtime?',
             'New pods are added and old ones removed in steps; by default at most 25% extra and 25% missing. For zero downtime you need a correct readiness probe, graceful shutdown on SIGTERM, and database changes that work with both versions. kubectl rollout undo goes back.'),
        card('A pod is in CrashLoopBackOff. What do you do?',
             'It keeps starting and crashing, and Kubernetes waits longer each time. Run kubectl describe pod for events and the exit code, and kubectl logs --previous for the crashed container\'s output. Usual causes: missing config or secret, a failing liveness probe, out of memory, or a wrong command.',
             b=['ImagePullBackOff: wrong image name or no access.', 'Pending: no node has room for its requests.']),
        card('How does autoscaling work?',
             'The HPA compares a metric with its target: new count = ceil(current pods × current ÷ target). With 4 pods at 90% CPU and a 60% target, that\'s 6. It needs CPU requests to be set. A separate node autoscaler adds machines when pods don\'t fit.'),
        card('Are Kubernetes Secrets secure?',
             'Not by default. They\'re base64 encoded, not encrypted, and stored unencrypted in etcd. Turn on encryption at rest, limit access with RBAC, and consider an outside store such as AWS Secrets Manager or Vault.', co='F'),
    ],
)

CICD = topic(
    'cicd', 'CI/CD', 'DevOps',
    'Pipeline stages, delivery vs deployment, blue-green and canary, rollbacks, database changes.',
    'PFS',
    [
        ('Words', [
            'CI: merge small changes often; every one is built and tested automatically.',
            'Continuous delivery: always ready to release, with a person pressing the button. Continuous deployment: no button.',
        ]),
        ('Habits', [
            'Build once, then promote the same artifact through every environment. Only configuration differs.',
            'Fast checks first. Keep secrets in the pipeline\'s store, never in code.',
            'Make going back easy: it\'s the quickest way to end an incident.',
        ]),
    ],
    [
        ('Typical stages', 'Lint → unit tests → build → scan → integration tests → deploy → smoke test.'),
        ('Rolling', 'Replace instances a few at a time.'),
        ('Blue-green', 'Two full environments; switch traffic at once.'),
        ('Canary', 'Give a small share of traffic to the new version first.'),
        ('Feature flag', 'Ship the code switched off; turn it on later.'),
        ('Infrastructure as code', 'Servers and networks described in files: Terraform.'),
        ('Artifact', 'The built thing: a jar or an image.'),
    ],
    [
        card('Continuous delivery vs continuous deployment?',
             'In both, every change is built, tested and ready to go out. With delivery, a person approves the release. With deployment, it goes live by itself once all checks pass. Banks usually do delivery, because changes need approval.'),
        card('Walk through a good pipeline for a Spring Boot service.',
             'On a pull request: compile, lint, unit tests and static analysis. On merge: build one Docker image tagged with the commit, scan it, run integration tests, deploy to staging and smoke test. Then release that same image to production gradually, watching error rate and latency, with automatic rollback.'),
        card('Blue-green vs canary vs rolling?',
             'Rolling replaces instances bit by bit: cheap, but both versions run together. Blue-green keeps two environments and switches all traffic: instant rollback, double the cost for a while. Canary sends a few percent to the new version and grows if metrics stay good: safest for risky changes, and needs good monitoring.'),
        card('How do you change a database column without downtime?',
             'Expand, then contract. Add the new column, deploy code that writes both and reads the old one, backfill the data, switch reads to the new one, and only later drop the old column. Every step works with the version before it, so you can roll back at any point.', co='PF'),
    ],
)

TOPICS = [DOCKER, K8S, CICD]
