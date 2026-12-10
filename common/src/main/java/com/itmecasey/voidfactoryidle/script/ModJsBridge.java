package com.itmecasey.voidfactoryidle.script;

import com.itmecasey.voidfactoryidle.VoidFactory;
import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;

/**
 * Gives ModJS server and startup scripts a global named after the mod. ModJS is optional, so everything goes through reflection:
 * ModJS offers {@code ExtraBindings.register(BindingProvider)}, and the provider's {@code install(type, cx, scope)} adds the global.
 * Client scripts get nothing, since the mod's logic runs on the server. Without ModJS nothing is loaded and nothing fails.
 */
public final class ModJsBridge {
    private ModJsBridge() {
    }

    /** Whether ModJS's script type is the client one (its enum constant is named CLIENT). */
    public static boolean clientScript(Object type) {
        return type != null && "CLIENT".equals(String.valueOf(type));
    }

    /** Installs a global for server and startup scripts when ModJS is on the classpath; returns whether it did. */
    public static boolean install(String globalName, Object api) {
        return install(globalName, api, false);
    }

    /** Installs a global for client scripts only (menus, screens); returns whether it did. */
    public static boolean installClient(String globalName, Object api) {
        return install(globalName, api, true);
    }

    private static boolean install(String globalName, Object api, boolean forClient) {
        try {
            Class<?> provider = Class.forName("com.itmecasey.modjs.script.BindingProvider");
            Class<?> extra = Class.forName("com.itmecasey.modjs.script.ExtraBindings");
            Class<?> context = Class.forName("org.mozilla.javascript.Context");
            Class<?> scriptable = Class.forName("org.mozilla.javascript.Scriptable");
            Class<?> scriptableObject = Class.forName("org.mozilla.javascript.ScriptableObject");
            Method javaToJs = context.getMethod("javaToJS", Object.class, scriptable);
            Method put = scriptableObject.getMethod("putProperty", scriptable, String.class, Object.class);
            InvocationHandler handler = (proxy, method, args) -> {
                if (method.getName().equals("install") && args != null && args.length == 3) {
                    if (clientScript(args[0]) != forClient) {
                        return null;
                    }
                    put.invoke(null, args[2], globalName, javaToJs.invoke(null, api, args[2]));
                    return null;
                }
                return switch (method.getName()) {
                    case "toString" -> globalName + " binding";
                    case "hashCode" -> System.identityHashCode(proxy);
                    case "equals" -> proxy == args[0];
                    default -> null;
                };
            };
            Object binding = Proxy.newProxyInstance(provider.getClassLoader(), new Class<?>[] {provider}, handler);
            extra.getMethod("register", provider).invoke(null, binding);
            VoidFactory.LOGGER.info("ModJS scripts can use the {} global", globalName);
            return true;
        } catch (ClassNotFoundException e) {
            return false;
        } catch (ReflectiveOperationException | RuntimeException | LinkageError e) {
            VoidFactory.LOGGER.warn("Could not add the {} global to ModJS: {}", globalName, e.toString());
            return false;
        }
    }
}
