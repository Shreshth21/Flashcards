package notification.service;

import java.util.Map;

/** "Hi {name}" + data → text. */
public class Templates {
    private final Map<String, String> templates;

    public Templates(Map<String, String> templates) {
        this.templates = templates;
    }

    public String render(String name, Map<String, String> data) {
        String t = templates.get(name);
        for (Map.Entry<String, String> e : data.entrySet()) t = t.replace("{" + e.getKey() + "}", e.getValue());
        return t;
    }
}
