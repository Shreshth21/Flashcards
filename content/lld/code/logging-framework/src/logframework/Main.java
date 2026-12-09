package logframework;

import java.util.ArrayList;
import java.util.List;
import logframework.appender.AsyncAppender;
import logframework.appender.ConsoleAppender;
import logframework.appender.MemoryAppender;
import logframework.core.LogLevel;
import logframework.core.Logger;
import logframework.core.LoggerFactory;
import logframework.format.JsonFormatter;
import logframework.format.PlainFormatter;

/** Demo: levels, a child logger inheriting from its parent, and async writing from many threads. */
public class Main {
    public static void main(String[] args) throws Exception {
        LoggerFactory f = LoggerFactory.get();
        f.root().addAppender(new ConsoleAppender(new PlainFormatter()));
        MemoryAppender errorsAsJson = new MemoryAppender(new JsonFormatter(), LogLevel.ERROR);
        f.logger("com.app").addAppender(errorsAsJson);

        Logger db = f.logger("com.app.db");
        db.debug("connection pool warming up");      // dropped: root level is INFO
        db.info("connected to primary");
        db.error("query timed out after 2s");
        System.out.println("JSON appender on com.app kept: " + errorsAsJson.lines());

        f.logger("com.app").setLevel(LogLevel.DEBUG);
        db.debug("now visible: com.app is at DEBUG and com.app.db inherits it");

        MemoryAppender sink = new MemoryAppender(new PlainFormatter(), LogLevel.DEBUG);
        Logger busy = f.logger("busy");
        busy.setAdditive(false);
        AsyncAppender async = new AsyncAppender(sink, 1_000);
        {
            busy.addAppender(async);
            busy.setLevel(LogLevel.DEBUG);
            List<Thread> threads = new ArrayList<>();
            for (int t = 0; t < 4; t++) {
                Thread th = new Thread(() -> {
                    for (int i = 0; i < 2_000; i++) busy.info("event " + i);
                    busy.error("done");
                });
                threads.add(th);
                th.start();
            }
            for (Thread th : threads) th.join();
            async.shutdown();
            long errors = sink.lines().stream().filter(l -> l.contains("ERROR")).count();
            System.out.println("Async: written " + sink.lines().size() + ", dropped (INFO only) " + async.dropped() + ", ERROR lines kept " + errors + "/4");
        }
    }
}
