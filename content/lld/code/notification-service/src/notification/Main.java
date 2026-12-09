package notification;

import java.util.List;
import java.util.Map;
import notification.channel.ChannelFactory;
import notification.channel.EmailChannel;
import notification.channel.PushChannel;
import notification.channel.SmsChannel;
import notification.model.ChannelType;
import notification.model.Notification;
import notification.model.Priority;
import notification.service.NotificationService;
import notification.service.PreferenceStore;
import notification.service.Templates;

/** Demo: an OTP jumps a marketing queue, a duplicate is dropped, SMS retries, push dead-letters. */
public class Main {
    public static void main(String[] args) throws Exception {
        EmailChannel email = new EmailChannel();
        SmsChannel sms = new SmsChannel(2);
        ChannelFactory factory = new ChannelFactory().register(ChannelType.EMAIL, email).register(ChannelType.SMS, sms).register(ChannelType.PUSH, new PushChannel());
        PreferenceStore prefs = new PreferenceStore() {
            public List<ChannelType> channels(String user, String template) {
                if (template.equals("otp")) return List.of(ChannelType.SMS);
                if (template.equals("order")) return List.of(ChannelType.EMAIL, ChannelType.PUSH);
                return List.of(ChannelType.EMAIL);
            }

            public String address(String user, ChannelType c) {
                return c == ChannelType.EMAIL ? user + "@example.com" : c == ChannelType.SMS ? "+91-98450-00" + user.length() : "device-" + user;
            }
        };
        Templates templates = new Templates(Map.of("otp", "Your code is {code}", "promo", "Hi {name}, 20% off today", "order", "Order {id} shipped"));
        NotificationService svc = new NotificationService(factory, prefs, templates, 1, 5);

        for (int i = 0; i < 5; i++) svc.send(new Notification("promo-" + i, "u" + i, "promo", Map.of("name", "user" + i), Priority.LOW));
        svc.send(new Notification("otp-ana-1", "ana", "otp", Map.of("code", "482913"), Priority.HIGH));
        boolean dup = svc.send(new Notification("otp-ana-1", "ana", "otp", Map.of("code", "482913"), Priority.HIGH));
        svc.send(new Notification("order-77", "ben", "order", Map.of("id", "77"), Priority.LOW));
        svc.start(); // a burst is already queued: the HIGH-priority OTP still goes first
        svc.shutdown();

        System.out.println("Duplicate OTP accepted? " + dup);
        svc.log().forEach(l -> System.out.println("  " + l));
        System.out.println("Dead letters: " + svc.deadLetters());
    }
}
