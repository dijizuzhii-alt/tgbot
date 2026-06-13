import logging
from aiohttp import web
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

# 1. 开启日志
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# 2. 全局内存记忆变量
SAVED_CHAT_ID = None
SAVED_MESSAGE_ID = None

async def handle_all_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global SAVED_CHAT_ID, SAVED_MESSAGE_ID
    if not update.message: return
    user_id = update.effective_user.id
    chat_type = update.message.chat.type
    text = update.message.text or update.message.caption or ""
    
    # 【存消息：只限主人在私聊发消息（可包含图片/视频/实体按钮）】
    if user_id == 7343053765 and chat_type == "private":
        SAVED_CHAT_ID = update.message.chat_id
        SAVED_MESSAGE_ID = update.message.message_id
        await update.message.reply_text("✨ 报告主人：最新活动广告（包含大图/视频/实体跳转按钮）已成功存入云端内存！群里有人唤醒时我将原样发送。")
        return

    # 【群组触发：任何人 @ 机器人用户名】
    if "@hbxybot" in text:
        if SAVED_CHAT_ID and SAVED_MESSAGE_ID:
            try:
                # 终极克隆接口：完美复制原消息的所有多媒体和实体跳转键盘
                await context.bot.copy_message(
                    chat_id=update.effective_chat.id,
                    from_chat_id=SAVED_CHAT_ID,
                    message_id=SAVED_MESSAGE_ID
                )
            except Exception as e:
                logging.error(f"发送失败: {e}")
        else:
            await update.message.reply_text("你好！主人还没有在私聊里喂给我广告内容哦~")

# 网页服务响应（应付 Render/HuggingFace 的端口检查，防止报错拉闸）
async def handle_web(request):
    return web.Response(text="Bot is perfectly running!")

# 后台异步启动机器人
async def start_bot_background(app_web):
    TOKEN = "8564077981:AAG-boZu8lLeZN2mYNP4OWDSetKTh567VCk"
    BASE_URL = "https://api.telegram.org/bot"
    
    tg_app = Application.builder().token(TOKEN).base_url(BASE_URL).build()
    tg_app.add_handler(MessageHandler(filters.ALL, handle_all_messages))
    
    await tg_app.initialize()
    await tg_app.updater.start_polling()
    await tg_app.start()
    print("🤖 机器人后台监听已在网页服务后成功建立！")

def main():
    web_app = web.Application()
    web_app.router.add_get('/', handle_web)
    web_app.on_startup.append(start_bot_background)
    
    # 优先启动网页，抢占 Render 默认的网页端口
    print("🚀 正在优先启动网页服务接收检测...")
    web.run_app(web_app, host='0.0.0.0', port=10000)

if __name__ == '__main__':
    main()
