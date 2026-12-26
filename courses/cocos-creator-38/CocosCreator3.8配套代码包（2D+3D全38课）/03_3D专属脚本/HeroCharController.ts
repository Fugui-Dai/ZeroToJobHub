import {
    _decorator, Component, CapsuleCharacterController, Vec3,
    CharacterControllerContact, input, Input, EventKeyboard, KeyCode
} from 'cc';
const { ccclass, property } = _decorator;

@ccclass('HeroCharController')
export class HeroCharController extends Component {
    @property(CapsuleCharacterController)
    charCtrl: CapsuleCharacterController | null = null;

    @property
    moveSpeed: number = 6;

    @property
    jumpSpeed: number = 7;

    @property
    gravity: number = -18;

    private velocityY: number = 0;
    private keys = { w: false, s: false, a: false, d: false };
    private motion = new Vec3();

    onLoad() {
        input.on(Input.EventType.KEY_DOWN, this.onKeyDown, this);
        input.on(Input.EventType.KEY_UP, this.onKeyUp, this);
        this.charCtrl?.on('onControllerColliderHit', this.onHit, this);
    }

    onDestroy() {
        input.off(Input.EventType.KEY_DOWN, this.onKeyDown, this);
        input.off(Input.EventType.KEY_UP, this.onKeyUp, this);
        this.charCtrl?.off('onControllerColliderHit', this.onHit, this);
    }

    onKeyDown(e: EventKeyboard) {
        if (e.keyCode === KeyCode.KEY_W) this.keys.w = true;
        if (e.keyCode === KeyCode.KEY_S) this.keys.s = true;
        if (e.keyCode === KeyCode.KEY_A) this.keys.a = true;
        if (e.keyCode === KeyCode.KEY_D) this.keys.d = true;
        if (e.keyCode === KeyCode.SPACE && this.charCtrl?.isGrounded) {
            this.velocityY = this.jumpSpeed;
        }
    }

    onKeyUp(e: EventKeyboard) {
        if (e.keyCode === KeyCode.KEY_W) this.keys.w = false;
        if (e.keyCode === KeyCode.KEY_S) this.keys.s = false;
        if (e.keyCode === KeyCode.KEY_A) this.keys.a = false;
        if (e.keyCode === KeyCode.KEY_D) this.keys.d = false;
    }

    update(deltaTime: number) {
        if (!this.charCtrl) return;

        // 1. 重力计算（接地时归零，防无限累积负速度！）
        if (this.charCtrl.isGrounded && this.velocityY < 0) {
            this.velocityY = -0.5;
        } else {
            this.velocityY += this.gravity * deltaTime;
        }

        // 2. 水平方向输入（并归一化防斜着跑更快！）
        let dx = (this.keys.d ? 1 : 0) - (this.keys.a ? 1 : 0);
        let dz = (this.keys.s ? 1 : 0) - (this.keys.w ? 1 : 0);
        const len = Math.sqrt(dx * dx + dz * dz);
        if (len > 0) {
            dx /= len;
            dz /= len;
        }

        // 3. 交给 move() 自动处理斜坡、台阶、贴墙滑动！
        this.motion.set(dx * this.moveSpeed * deltaTime, this.velocityY * deltaTime, dz * this.moveSpeed * deltaTime);
        this.charCtrl.move(this.motion);
    }

    onHit(hit: CharacterControllerContact) {
        // 如果撞到了动态木箱/球，可以在这里给它一个水平推力
        const rb = hit.collider.attachedRigidBody;
        if (!rb || rb.isKinematic || hit.motionDirection.y < -0.1) return;
        const push = new Vec3(hit.motionDirection.x * 2, 0, hit.motionDirection.z * 2);
        rb.setLinearVelocity(push);
    }
}
