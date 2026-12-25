# WebRobot SDK for Java and Scala

The official client for the [WebRobot](https://www.webrobot.eu) API. Clients for Python, TypeScript, PHP and Go are in
[WebRobot-Ltd/sdks](https://github.com/WebRobot-Ltd/sdks).

## Install

Java 8 or later, through [JitPack](https://jitpack.io/#WebRobot-Ltd/webrobot-sdk):

```xml
<repositories>
  <repository><id>jitpack.io</id><url>https://jitpack.io</url></repository>
</repositories>

<dependency>
  <groupId>com.github.WebRobot-Ltd</groupId>
  <artifactId>webrobot-sdk</artifactId>
  <version>v2.0.0</version>
</dependency>
```

## First call

Create an API key in the [console](https://www.webrobot.eu), under **API keys**. It is written as `key_id:secret`.

```java
import WebRobot.Cli.Sdk.openapi.OpenApiSdkAdapter;

OpenApiSdkAdapter webrobot = new OpenApiSdkAdapter()
        .withApiKey("X-API-Key", System.getenv("WEBROBOT_API_KEY"));

System.out.println(webrobot.api().getAllProjects(null));
```

`webrobot.api()` has a method for every operation of the API. `webrobot.generic()` calls any path and returns JSON.

## Coming from 0.3

Version 2.0.0 follows the current API, which has about three times as many operations. The default address is now
`https://api.webrobot.eu/api`: if your code passes the old one, add `/api`. A few methods have a new name, and answers
without a fixed shape are returned as `Object`.

## Build

```bash
./scripts/update-openapi-snapshot.sh    # optional: refresh the API description
mvn package -DskipTests -Drevision=2.0.0
```

## Help

[Documentation](https://docs.webrobot.eu) · [Report a problem](https://github.com/WebRobot-Ltd/webrobot-sdk/issues)
