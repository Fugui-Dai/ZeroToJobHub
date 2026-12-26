// WSClient.ts —— 精简清晰的 WebSocket 骨架（含心跳 + 自动重连）
export class WSClient {
    private ws: WebSocket | null = null;
    private url: string = '';
    private heartbeatTimer: number = 0;
    private reconnectTimer: number = 0;
    private manualClose: boolean = false;

    connect(url: string) {
        this.url = url;
        this.manualClose = false;
        this.ws = new WebSocket(url);

        this.ws.onopen = () => {
            console.log('WebSocket 已连接！');
            this.startHeartbeat();
        };

        this.ws.onmessage = (evt) => {
            if (evt.data === 'pong') return; // 心跳回执，忽略即可
            const msg = JSON.parse(evt.data);
            console.log('收到服务器推送：', msg);
            // 这里通常通过第 11 课的 EventTarget 广播给各业务模块！
        };

        this.ws.onclose = () => {
            this.stopHeartbeat();
            if (!this.manualClose) {
                console.warn('意外断开，3 秒后自动重连...');
                this.scheduleReconnect();
            }
        };

        this.ws.onerror = (err) => {
            console.warn('WebSocket 出错：', err);
        };
    }

    send(data: any) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify(data));
        }
    }

    close() {
        this.manualClose = true;
        this.stopHeartbeat();
        if (this.reconnectTimer) {
            clearTimeout(this.reconnectTimer);
            this.reconnectTimer = 0;
        }
        this.ws?.close();
    }

    private startHeartbeat() {
        this.stopHeartbeat();
        this.heartbeatTimer = setInterval(() => {
            this.send({ type: 'ping' });
        }, 10000); // 每 10 秒发一次心跳
    }

    private stopHeartbeat() {
        if (this.heartbeatTimer) {
            clearInterval(this.heartbeatTimer);
            this.heartbeatTimer = 0;
        }
    }

    private scheduleReconnect() {
        if (this.reconnectTimer) return;
        this.reconnectTimer = setTimeout(() => {
            this.reconnectTimer = 0;
            this.connect(this.url);
        }, 3000);
    }
}
