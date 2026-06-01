from pathlib import Path

from AppKit import (
    NSApplication,
    NSApplicationActivationPolicyAccessory,
    NSWindow,
    NSImageView,
    NSImage,
    NSMakeRect,
    NSColor,
    NSBorderlessWindowMask,
    NSFloatingWindowLevel,
    NSScreen,
    NSEvent,
)
from Foundation import NSObject, NSTimer


class AgentRocky(NSObject):
    def applicationDidFinishLaunching_(self, notification):
        self.base = Path(__file__).parent

        # actual sprite size
        self.sprite_w = 48
        self.sprite_h = 48

        # invisible clickable area
        self.w = 110
        self.h = 90

        self.margin = 20

        self.images = {
            "stand": NSImage.alloc().initWithContentsOfFile_(
                str(self.base / "stand.png")
            ),
            "walk1": NSImage.alloc().initWithContentsOfFile_(
                str(self.base / "walkleft1.png")
            ),
            "walk2": NSImage.alloc().initWithContentsOfFile_(
                str(self.base / "walkleft2.png")
            ),
            "jazz1": NSImage.alloc().initWithContentsOfFile_(
                str(self.base / "jazz1.png")
            ),
            "jazz2": NSImage.alloc().initWithContentsOfFile_(
                str(self.base / "jazz2.png")
            ),
            "jazz3": NSImage.alloc().initWithContentsOfFile_(
                str(self.base / "jazz3.png")
            ),
        }

        # force sprite resize
        for img in self.images.values():
            img.setSize_((self.sprite_w, self.sprite_h))

        screen = NSScreen.mainScreen().visibleFrame()

        # bottom left corner
        self.x = screen.origin.x + self.margin
        self.y = screen.origin.y + self.margin

        self.dx = 2
        self.walking = False
        self.frame = 0
        self.was_inside = False

        # transparent borderless window
        self.window = NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
            NSMakeRect(self.x, self.y, self.w, self.h),
            NSBorderlessWindowMask,
            2,
            False,
        )

        self.window.setOpaque_(False)
        self.window.setBackgroundColor_(NSColor.clearColor())
        self.window.setHasShadow_(False)
        self.window.setLevel_(NSFloatingWindowLevel)
        self.window.setIgnoresMouseEvents_(False)

        # sprite view
        self.image_view = NSImageView.alloc().initWithFrame_(
            NSMakeRect(
                (self.w - self.sprite_w) / 2,
                0,
                self.sprite_w,
                self.sprite_h,
            )
        )

        self.image_view.setImageScaling_(0)
        self.image_view.setImage_(self.images["stand"])

        self.window.contentView().addSubview_(self.image_view)

        self.window.makeKeyAndOrderFront_(None)

        # timer
        self.timer = (
            NSTimer.scheduledTimerWithTimeInterval_target_selector_userInfo_repeats_(
                1 / 30,
                self,
                "tick:",
                None,
                True,
            )
        )

    def applicationShouldTerminateAfterLastWindowClosed_(self, sender):
        return True

    def tick_(self, timer):
        screen = NSScreen.mainScreen().visibleFrame()

        mouse = NSEvent.mouseLocation()
        frame = self.window.frame()

        # BIG hitbox
        inside = (
            frame.origin.x <= mouse.x <= frame.origin.x + frame.size.width
            and frame.origin.y <= mouse.y <= frame.origin.y + frame.size.height
        )

        # toggle walking when entering hitbox
        if inside and not self.was_inside:
            self.walking = not self.walking

        self.was_inside = inside

        # movement
        if self.walking:
            self.x += self.dx

            # bounce off edges
            if self.x <= screen.origin.x + self.margin:
                self.x = screen.origin.x + self.margin
                self.dx *= -1

            if self.x + self.w >= (
                screen.origin.x + screen.size.width - self.margin
            ):
                self.x = (
                    screen.origin.x
                    + screen.size.width
                    - self.w
                    - self.margin
                )
                self.dx *= -1

            # walking animation
            image_key = (
                "walk1"
                if (self.frame // 8) % 2 == 0
                else "walk2"
            )

        else:
            image_key = "stand"

        self.image_view.setImage_(self.images[image_key])

        self.window.setFrameOrigin_((self.x, self.y))

        self.frame += 1


app = NSApplication.sharedApplication()

# no dock icon
app.setActivationPolicy_(NSApplicationActivationPolicyAccessory)

delegate = AgentRocky.alloc().init()
app.setDelegate_(delegate)

app.run()
