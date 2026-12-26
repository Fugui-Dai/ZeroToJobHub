import {
    _decorator, Component, RigidBody, Collider, ICollisionEvent,
    input, Input, EventKeyboard, KeyCode, Vec3
} from 'cc';
const { ccclass, property } = _decorator;

@ccclass('BallController')
export class BallController extends Component {
    @property
    moveSpeed: number = 6;

    @property
    jumpForce: number = 7;

    private rb: RigidBody | null = null;
    private collider: Collider | null = null;
    private isGrounded: boolean = false;

    private moveInput = { left: false, right: false, forward: false, back: false };

    onLoad() {
        this.rb = this.getComponent(RigidBody);
        this.collider = this.getComponent(Collider);

        input.on(Input.EventType.KEY_DOWN, this.onKeyDown, this);
        input.on(Input.EventType.KEY_UP, this.onKeyUp, this);

        // 3D 物理碰撞事件监听（注意名字是 'onCollisionEnter'，和 2D 不同！）
        if (this.collider) {
            this.collider.on('onCollisionEnter', this.onCollisionEnter, this);
        }
    }

    onDestroy() {
        input.off(Input.EventType.KEY_DOWN, this.onKeyDown, this);
        input.off(Input.EventType.KEY_UP, this.onKeyUp, this);
        if (this.collider) {
            this.collider.off('onCollisionEnter', this.onCollisionEnter, this);
        }
    }

    onKeyDown(event: EventKeyboard) {
        if (event.keyCode === KeyCode.KEY_A || event.keyCode === KeyCode.ARROW_LEFT) this.moveInput.left = true;
        if (event.keyCode === KeyCode.KEY_D || event.keyCode === KeyCode.ARROW_RIGHT) this.moveInput.right = true;
        if (event.keyCode === KeyCode.KEY_W || event.keyCode === KeyCode.ARROW_UP) this.moveInput.forward = true;
        if (event.keyCode === KeyCode.KEY_S || event.keyCode === KeyCode.ARROW_DOWN) this.moveInput.back = true;

        // 按空格起跳（必须在地上才让跳，防止无限“空中二段飞”！）
        if (event.keyCode === KeyCode.SPACE && this.isGrounded && this.rb) {
            this.isGrounded = false;
            const vel = new Vec3();
            this.rb.getLinearVelocity(vel);
            vel.y = this.jumpForce;
            this.rb.setLinearVelocity(vel);
        }
    }

    onKeyUp(event: EventKeyboard) {
        if (event.keyCode === KeyCode.KEY_A || event.keyCode === KeyCode.ARROW_LEFT) this.moveInput.left = false;
        if (event.keyCode === KeyCode.KEY_D || event.keyCode === KeyCode.ARROW_RIGHT) this.moveInput.right = false;
        if (event.keyCode === KeyCode.KEY_W || event.keyCode === KeyCode.ARROW_UP) this.moveInput.forward = false;
        if (event.keyCode === KeyCode.KEY_S || event.keyCode === KeyCode.ARROW_DOWN) this.moveInput.back = false;
    }

    onCollisionEnter(event: ICollisionEvent) {
        if (event.otherCollider.node.name === 'Ground') {
            this.isGrounded = true;
        }
    }

    update(deltaTime: number) {
        if (!this.rb) return;

        let dirX = 0;
        let dirZ = 0;
        if (this.moveInput.left) dirX -= 1;
        if (this.moveInput.right) dirX += 1;
        if (this.moveInput.forward) dirZ -= 1; // 默认向前是 -Z
        if (this.moveInput.back) dirZ += 1;

        // 先保留原本的垂直速度 vel.y（重力下落不能被覆盖掉！）
        const vel = new Vec3();
        this.rb.getLinearVelocity(vel);
        vel.x = dirX * this.moveSpeed;
        vel.z = dirZ * this.moveSpeed;
        this.rb.setLinearVelocity(vel);
    }
}
