"""Operating system basics. The full lessons live at learn.shreshthverma.com/os. Checked against the Linux man pages, kernel docs and JEPs."""
from techlib import card, topic

COURSE = 'https://learn.shreshthverma.com/os/'

PROC = topic(
    'os-processes', 'Processes, threads and scheduling', 'Operating systems',
    'Kernel and system calls, process vs thread, context switches, scheduling, virtual threads, signals.',
    'PFS',
    [
        ('Who does what', [
            'The kernel controls the hardware. Programs run in user mode and ask it for things through system calls.',
            'A process is a running program with its own memory. Threads run inside it and share that memory.',
            'Each thread has its own stack and registers.',
        ]),
        ('Sharing the CPU', [
            'The scheduler gives each thread a short turn. Swapping threads is a context switch, and it costs time.',
            'A waiting thread uses no CPU. That\'s why servers can have more threads than cores.',
        ]),
    ],
    [
        ('Process states', 'New, ready, running, waiting (blocked), terminated.'),
        ('fork / exec', 'Copy this process · replace its program.'),
        ('Zombie', 'Finished, but its parent hasn\'t collected its exit status.'),
        ('Orphan', 'Its parent ended first; it gets adopted, usually by PID 1.'),
        ('SIGTERM / SIGKILL', 'Please stop (can be handled) · stop now (can\'t be).'),
        ('Round robin', 'Equal turns in order.'),
        ('Linux scheduler', 'EEVDF, replacing CFS from kernel 6.6: fair shares, earliest deadline first.'),
        ('Load average', 'Threads running, waiting for CPU, or stuck in uninterruptible waits (often disk).'),
    ],
    [
        card('Process vs thread?',
             'A process has its own memory, so one crash doesn\'t take down another, but starting and switching cost more. Threads in a process share memory and open files, so talking is cheap, but they can corrupt each other\'s data and need locks. Chrome uses processes for isolation; a Spring server uses threads.'),
        card('What is a context switch, and why does it cost?',
             'The CPU saves one thread\'s registers and loads another\'s. The direct cost is small, but the new thread finds caches full of someone else\'s data, and switching process also changes the memory map. Too many runnable threads means more switching and less work.'),
        card('What happens on a system call?',
             'The program puts the request in registers and runs a special instruction. The CPU switches to kernel mode, the kernel checks and does the work, then returns to user mode. It costs more than a normal function call, which is why we buffer reads and writes.'),
        card('How many threads should a pool have?',
             'For CPU-heavy work, about the number of cores. For work that mostly waits, more: roughly cores × (1 + wait time ÷ compute time). With 8 cores, 90 ms waiting and 10 ms computing, that\'s 80. Treat it as a start and measure. The database pool is often the real limit.'),
        card('Virtual threads: what problem do they solve?',
             'A platform thread ties up an operating system thread even while waiting. Virtual threads (Java 21) are managed by the JVM: when one waits for I/O, its carrier thread runs another. So you can have huge numbers with simple blocking code. They help waiting work, not CPU-heavy work. Since JDK 24, synchronized no longer pins the carrier.', co='PF'),
        card('What happens when you run a command in a shell?',
             'The shell calls fork to make a copy of itself, and the copy calls exec to load the program. The shell then waits for it to finish and collects its exit status. fork is cheap because memory pages are shared until one side writes (copy-on-write).', co='PF'),
    ],
    lessons=[('What an operating system does', COURSE + 'what-an-os-does'), ('Processes', COURSE + 'processes'), ('Threads', COURSE + 'threads'), ('CPU scheduling', COURSE + 'scheduling')],
)

SYNC = topic(
    'os-sync', 'Locks and deadlocks', 'Operating systems',
    'Race conditions, mutex, semaphore, condition variables, deadlock conditions and prevention, starvation.',
    'PFS',
    [
        ('Races', [
            'count++ is read, add, write. Two threads can read the same value and lose an update.',
            'The critical section is the code only one thread may run at a time. Keep it short.',
        ]),
        ('Deadlock', [
            'Needs all four: mutual exclusion, hold and wait, no pre-emption, circular wait. Break one and it can\'t happen.',
            'The usual fix: always take locks in the same order.',
        ]),
    ],
    [
        ('Mutex', 'One at a time; the thread that locks it unlocks it.'),
        ('Semaphore', 'A counter of permits: up to N at once.'),
        ('Condition variable', 'Sleep until something is true. Re-check in a while loop.'),
        ('Spinlock', 'Keep trying without sleeping; only for very short waits.'),
        ('Compare-and-swap', 'Change a value only if it\'s still what you read.'),
        ('Livelock', 'Both keep reacting to each other and get nowhere.'),
        ('Starvation', 'One thread never gets its turn.'),
        ('Priority inversion', 'A low-priority thread holds a lock that a high one needs.'),
    ],
    [
        card('What is a race condition? Show one.',
             'The result depends on who runs first. Two threads read count = 5, both add one, both write 6: one update is lost. Fix it with a lock, an atomic instruction, or by not sharing the data.'),
        card('Mutex vs semaphore?',
             'A mutex protects one thing: one thread holds it and the same thread releases it. A semaphore counts permits: up to N threads can pass, and any thread may release. Use a mutex for a critical section, and a semaphore to limit something, such as 10 connections.'),
        card('What are the four conditions for deadlock, and how do you prevent it?',
             'Mutual exclusion (only one can hold it), hold and wait (keep one, ask for another), no pre-emption (it can\'t be taken away), and circular wait (a ring of waiting). Break any one: take locks in a fixed order, take them all at once, or use tryLock with a timeout and release everything.'),
        card('Deadlock vs livelock vs starvation?',
             'Deadlock: everyone waits and nobody moves. Livelock: they keep moving but get nowhere, like two people stepping the same way in a corridor. Starvation: the system works, but one thread never gets its turn.'),
        card('Why wait in a while loop and not an if?',
             'After waking, another thread may already have taken the item, and threads can also wake for no reason (spurious wakeups). Checking the condition again in a loop makes both safe.'),
    ],
    lessons=[('Race conditions and locks', COURSE + 'races-and-locks'), ('Deadlocks', COURSE + 'deadlocks')],
)

MEM = topic(
    'os-memory', 'Memory, files and I/O', 'Operating systems',
    'Virtual memory, paging, page faults, stack vs heap, swap, OOM, file descriptors, epoll, containers.',
    'PF',
    [
        ('Virtual memory', [
            'Each process sees its own private addresses. Page tables map them to real memory in pages, often 4 KB.',
            'The TLB caches recent translations. A page fault means the page isn\'t mapped right now.',
            'Too much swapping is thrashing: the machine is busy moving pages, not working.',
        ]),
        ('Files and I/O', [
            'An open file, socket or pipe is a file descriptor: a small number.',
            'Writes land in the page cache first. fsync pushes them to the disk.',
            'epoll lets one thread watch thousands of sockets.',
        ]),
    ],
    [
        ('Stack', 'One per thread; function calls; automatic; small.'),
        ('Heap', 'Shared; created on request; freed by you or a garbage collector.'),
        ('Minor / major fault', 'Page is in memory already · must be read from disk.'),
        ('Page replacement', 'FIFO, LRU, clock (a cheap LRU).'),
        ('OOM killer', 'When memory runs out, Linux picks a process and kills it.'),
        ('inode', 'A file\'s details; the name lives in the directory.'),
        ('Too many open files', 'A descriptor limit was hit, often because of a leak.'),
        ('Container', 'Namespaces (what it sees) + cgroups (what it uses).'),
    ],
    [
        card('What is virtual memory and why do we have it?',
             'Every process gets its own address space, and the hardware translates each address to real memory. It gives isolation (you can\'t touch another process), simplicity (every program sees a clean range), and lets memory be shared, loaded on demand or moved to disk.'),
        card('What is a page fault? Is it an error?',
             'Usually not. The program touched a page that isn\'t mapped yet, so the CPU asks the kernel. If the page can be set up from memory it\'s a minor fault; if it must be read from disk it\'s a major one, and far slower. Only an invalid address is an error: a segmentation fault.'),
        card('Stack vs heap?',
             'The stack holds each call\'s local variables and is freed automatically on return; every thread has one. The heap holds data that outlives a call and is shared by all threads. Deep recursion overflows the stack; keeping references you don\'t need fills the heap.'),
        card('How can one thread serve thousands of connections?',
             'It doesn\'t wait on any single one. It registers all sockets with epoll and asks "which are ready?", then handles only those. Nginx, Node.js and Netty work this way. The rule: never block that thread.', co='PF'),
        card('You called write() and the power failed. Is the data safe?',
             'Not necessarily. write usually only copies it to the page cache, and the kernel writes it to disk later. fsync waits until it\'s on the device. Databases call fsync on their log at commit, which is why commits cost time.', co='PF'),
        card('A Linux server is slow. How do you investigate?',
             'Check each resource in turn. CPU: top, and load against the number of cores. Memory: free -h (look at "available") and swap activity in vmstat 1. Disk: iostat -x. Network: ss -s. Then find the process, and look inside it: a thread dump for Java.', co='SF'),
    ],
    lessons=[('Memory', COURSE + 'memory'), ('Files and I/O', COURSE + 'files-and-io'), ('Talking processes, and containers', COURSE + 'ipc-and-containers'), ('Finding out why a server is slow', COURSE + 'debugging')],
)

TOPICS = [PROC, SYNC, MEM]
