from __future__ import annotations

from app.db.models import Language

RU: dict[str, str] = {
    # Common
    "common.banned": "⛔️ Ваш аккаунт заблокирован.",
    "common.error": "⚠️ Что-то пошло не так. Попробуйте ещё раз.",
    "common.not_found": "❌ Ничего не найдено.",
    "common.no_access": "⛔️ Нет доступа.",
    # Buttons
    "btn.back_menu": "↩️ Вернуться в меню",
    "btn.main_menu": "🏠 В меню",
    "btn.wallet": "👛 Добавить/изменить кошелёк",
    "btn.new_deal": "📄 Создать сделку",
    "btn.referral": "🔗 Реферальная ссылка",
    "btn.language": "🌐 Сменить язык / Change language",
    "btn.buyer": "🛒 Я покупатель",
    "btn.seller": "📦 Я продавец",
    "btn.bind_requisites": "💳 Привязать реквизиты",
    "btn.back_to_deal": "📄 Вернуться к созданию сделки",
    "btn.create_deal": "✅ Создать сделку",
    "btn.edit_amount": "✏️ Изменить сумму",
    "btn.cancel_deal": "❌ Отменить сделку",
    "btn.open_deal": "📄 Открыть сделку",
    "btn.share_invite": "📤 Отправить ссылку второй стороне",
    "btn.payinfo": "💳 Реквизиты для оплаты",
    "btn.send_money": "💸 Передать деньги гаранту",
    "btn.send_gift": "📦 Передать подарок гаранту",
    "btn.open_guarantor_chat": "💬 Открыть чат с @{guarantor}",
    "btn.gift_sent": "✅ Я отправил подарок",
    "btn.i_paid": "💸 Я оплатил",
    "btn.requisites": "💳 Реквизиты для оплаты",
    "btn.admin_stats": "📊 Статистика",
    "btn.admin_guarantor": "🏦 Реквизиты гаранта",
    "btn.admin_find": "🔎 Найти сделку",
    "btn.admin_gift": "📦 Подарок получен",
    "btn.admin_paid": "💰 Оплата получена",
    "btn.admin_complete": "✅ Завершить сделку",
    "btn.admin_cancel": "❌ Отменить сделку",
    "btn.lang_ru": "🇷🇺 Русский",
    "btn.lang_en": "🇬🇧 English",
    # Menu
    "menu.text": (
        "<b>Telegram P2P Guarantee</b>\n\n"
        "Добро пожаловать в <b>{brand}</b> — надёжный P2P-гарант\n\n"
        "👋 Покупайте и продавайте всё, что угодно — безопасно! От Telegram-подарков "
        "и NFT до токенов и фиата — сделки проходят легко и без риска.\n"
        "🔹 Удобное управление кошельками\n"
        "🔹 Реферальная система\n\n"
        "Выберите нужный раздел ниже:"
    ),
    # Language
    "lang.title": "🌐 <b>Язык / Language</b>\n\nВыберите язык интерфейса:",
    "lang.changed_ru": "✅ Язык изменён на русский.",
    "lang.changed_en": "✅ Language changed to English.",
    # Wallet
    "wallet.title": (
        "👛 <b>Кошелёк</b>\n\nТекущий кошелёк:\n<code>{address}</code>\n\n"
        "Отправьте новый TON-адрес, чтобы изменить кошелёк."
    ),
    "wallet.title_empty": (
        "👛 <b>Кошелёк</b>\n\nУ вас пока не привязан кошелёк.\n\n"
        "Отправьте TON-адрес (например, <code>EQ...</code>):"
    ),
    "wallet.saved": "✅ Кошелёк сохранён:\n<code>{address}</code>",
    "wallet.invalid": (
        "❌ Некорректный TON-адрес. Он должен начинаться с EQ/UQ и содержать 48 символов."
    ),
    # Requisites
    "req.title": (
        "💳 <b>Реквизиты</b>\n\nВыберите способ оплаты, для которого хотите привязать реквизиты:"
    ),
    "req.saved": "✅ Реквизиты для «{method}» сохранены.",
    "req.invalid_phone": "❌ Некорректный номер телефона. Попробуйте ещё раз.",
    "req.invalid_card": "❌ Некорректный номер карты. Введите 16–19 цифр.",
    "req.invalid_username": "❌ Некорректный username. Пример: @username",
    "req.invalid_address": "❌ Некорректный TON-адрес. Пример: EQ... (48 символов)",
    "req.invalid_bank": "❌ Введите название банка (минимум 2 символа).",
    "req.invalid_holder": "❌ Введите имя держателя карты (минимум 2 символа).",
    "req.prompt.ton_address": "💎 Введите TON-адрес для получения оплаты:",
    "req.prompt.sbp_phone": "📱 Введите номер телефона для СБП (например, +7 900 000-00-00):",
    "req.prompt.sbp_bank": "🏦 Введите название банка (например, Сбербанк):",
    "req.prompt.card_number": "💳 Введите номер карты (16–19 цифр):",
    "req.prompt.card_holder": "👤 Введите имя держателя карты:",
    "req.prompt.stars_username": "⭐️ Введите ваш Telegram-username для получения Stars (например, @username):",
    "req.details.sbp": "📱 {phone}\n🏦 {bank}",
    "req.details.card": "💳 {number}\n👤 {holder}",
    "req.details.stars": "⭐️ @{username}",
    "req.details.ton": "💎 <code>{address}</code>",
    # Methods
    "method.ton": "💎 TON",
    "method.sbp_rf": "🏦 СБП (RUB)",
    "method.card_rf": "💳 Карта РФ (RUB)",
    "method.card_ua": "💳 Карта UA (UAH)",
    "method.stars": "⭐️ STARS",
    # Deal
    "deal.role_title": "🤝 <b>Создание сделки</b>\n\nВыберите вашу роль в сделке:",
    "deal.gift_link_buyer": (
        "🎁 <b>Пришлите ссылку на подарок, который вы хотите купить:</b>\n\n"
        "<b>Пример:</b> https://t.me/nft/PlushPepe-1"
    ),
    "deal.gift_link_seller": (
        "🎁 <b>Пришлите ссылку на подарок, который вы хотите продать:</b>\n\n"
        "<b>Пример:</b> https://t.me/nft/PlushPepe-1"
    ),
    "deal.invalid_link": (
        "❌ Это не похоже на ссылку на подарок.\n\n"
        "Пришлите ссылку вида: https://t.me/nft/PlushPepe-1"
    ),
    "deal.method_title": "💱 <b>Выберите валюту / способ оплаты для этой сделки:</b>",
    "deal.requisites_missing": (
        "❌ У вас ещё не привязаны реквизиты для способа «{method}»!\n\n"
        "Сначала привяжите реквизиты для этой валюты, а затем вернитесь к созданию сделки."
    ),
    "deal.amount_prompt": "💰 Введите сумму сделки в {currency}:\n\nНапример: 1500",
    "deal.invalid_amount": (
        "❌ Некорректная сумма. Введите число больше нуля, например: 1500 или 12.5"
    ),
    "deal.summary": (
        "📋 <b>Проверьте детали сделки</b>\n\n"
        "🎁 Подарок: {gift}\n"
        "👤 Ваша роль: {role}\n"
        "💱 Способ оплаты: {method}\n"
        "💰 Сумма: {amount} {currency}\n"
        "🏦 Комиссия: {fee} {currency}\n\n"
        "Всё верно?"
    ),
    "deal.created": (
        "✅ <b>Сделка #{code} создана!</b>\n\n"
        "Отправьте ссылку ниже второй стороне, чтобы она присоединилась к сделке:\n{link}"
    ),
    "deal.card_title": "📄 <b>Сделка #{code}</b>",
    "deal.card_gift": '🎁 Подарок: <a href="{url}">{slug}</a>',
    "deal.card_role": "👤 Ваша роль: {role}",
    "deal.card_method": "💱 Способ оплаты: {method}",
    "deal.card_amount": "💰 Сумма: {amount} {currency}",
    "deal.card_fee": "🏦 Комиссия: {fee} {currency}",
    "deal.card_status": "📌 Статус: {status}",
    "deal.card_guarantor": "🏦 Гарант: @{guarantor}",
    "deal.gift_send_hint": (
        "📦 Отправьте подарок на аккаунт гаранта @{guarantor}. "
        "После этого покупатель сможет оплатить."
    ),
    "deal.payment_guarantor_note": (
        "ℹ️ Деньги переводятся гаранту @{guarantor}, а не продавцу. "
        "Гарант передаст их продавцу после получения подарка."
    ),
    "deal.gift_send_title": (
        "📦 <b>Передача подарка гаранту</b>\n\n"
        "Сделка: <b>#{code}</b>\n\n"
        "1. Откройте чат с гарантом @{guarantor}\n"
        "2. Отправьте подарок на этот аккаунт\n"
        "3. В комментарии укажите код сделки: <code>{code}</code>\n\n"
        "После отправки нажмите «✅ Я отправил подарок» — гарант проверит "
        "поступление и включит оплату для покупателя."
    ),
    "deal.gift_sent_ok": (
        "✅ Отметили отправку. Гарант проверит поступление подарка."
    ),
    "deal.gift_wait_counterparty": (
        "⏳ Вторая сторона ещё не присоединилась к сделке. "
        "Передать подарок можно после этого."
    ),
    "deal.gift_already_received": (
        "✅ Подарок уже отмечен как полученный гарантом."
    ),
    "deal.notify_gift_marked": (
        "🎁 Продавец передал подарок гаранту. Сделка #{code}"
    ),
    "deal.card_buyer": "🛒 Покупатель: {buyer}",
    "deal.card_seller": "📦 Продавец: {seller}",
    "deal.card_no_participant": "—",
    "deal.invite_line": "\n\n🔗 <b>Ссылка для второй стороны:</b>\n{link}",
    "deal.not_found": "❌ Сделка не найдена или уже удалена.",
    "deal.already_full": "❌ В этой сделке уже участвуют обе стороны.",
    "deal.joined": "✅ Вы присоединились к сделке #{code} как {role}.",
    "deal.notify_joined": "🔔 К сделке #{code} присоединился {role}: {who}",
    "deal.notify_status": "🔔 Статус сделки #{code}: {status}",
    "deal.cancelled": "❌ Сделка #{code} отменена.",
    "deal.not_participant": "⛔️ Вы не участвуете в этой сделке.",
    "deal.payment_wait_hint": (
        "ℹ️ Оплата появится здесь, когда гарант получит подарок от продавца."
    ),
    "deal.payment_hint": (
        "💸 Оплатите <b>{amount} {currency}</b> по реквизитам гаранта "
        "и нажмите «Я оплатил»."
    ),
    "deal.payment_check_hint": (
        "⏳ Вы отметили оплату — гарант проверяет поступление."
    ),
    "deal.payment_info_title": (
        "💳 <b>Реквизиты для оплаты</b>\n\n"
        "Сделка: <b>#{code}</b>\n"
        "Сумма: <b>{amount} {currency}</b>\n"
        "Способ: {method}\n\n"
        "{details}\n\n"
        "ℹ️ Деньги переводятся гаранту @{guarantor}, а не продавцу.\n\n"
        "После оплаты вернитесь к сделке и нажмите «Я оплатил»."
    ),
    "deal.payment_info_missing": (
        "⚠️ Реквизиты гаранта для «{method}» ещё не настроены. "
        "Свяжитесь с поддержкой."
    ),
    "deal.payment_claimed": "✅ Отметили оплату. Гарант проверит поступление.",
    "deal.notify_buyer_paid": "✅ Покупатель оплатил товар. Сделка #{code}",
    "deal.payment_already_claimed": (
        "Оплата уже отмечена, ждём подтверждения гаранта."
    ),
    "deal.back_to_deal": "◀️ К сделке",
    # Roles / statuses
    "role.buyer": "Покупатель",
    "role.seller": "Продавец",
    "status.waiting_counterparty": "⏳ Ожидает вторую сторону",
    "status.waiting_gift": "🎁 Ожидает подарок",
    "status.gift_held": "🔒 Подарок у гаранта",
    "status.waiting_payment": "⏳ Проверяем оплату",
    "status.paid": "💰 Оплачено",
    "status.completed": "✅ Завершена",
    "status.cancelled": "❌ Отменена",
    "status.disputed": "⚠️ Спор",
    # Referral
    "ref.title": (
        "🔗 <b>Реферальная ссылка</b>\n\n"
        "Приглашайте друзей и получайте <b>{percent}%</b> от комиссии с их сделок.\n\n"
        "👥 Приглашено: <b>{count}</b>\n"
        "💰 Заработано: <b>{earned}</b>\n\n"
        "Ваша ссылка:\n<code>{link}</code>"
    ),
    "ref.applied": "🎉 Реферальная ссылка применена!",
    # Admin
    "admin.title": (
        "🛠 <b>Админ-панель</b>\n\n"
        "👥 Пользователей: <b>{users}</b>\n"
        "📄 Сделок всего: <b>{deals}</b>\n"
        "🔥 Активных: <b>{active}</b>"
    ),
    "admin.guarantor_title": (
        "🏦 <b>Реквизиты гаранта</b>\n\n"
        "Выберите способ оплаты, чтобы задать или изменить реквизиты:"
    ),
    "admin.guarantor_current": (
        "🏦 <b>Реквизиты гаранта: {method}</b>\n\n{details}\n\n"
        "Отправьте новые данные, чтобы изменить."
    ),
    "admin.guarantor_saved": "✅ Реквизиты гаранта для «{method}» сохранены.",
    "admin.deal_prompt": "🔎 Введите код сделки:",
    "admin.deal_not_found": "❌ Сделка не найдена.",
    "admin.action_done": "✅ Готово.",
    "admin.no_access": "⛔️ Нет доступа.",
    "admin.notify_payment_claimed": (
        "✅ Покупатель оплатил товар. Сделка #{code} "
        "({amount} {currency}). Проверьте поступление."
    ),
    "admin.notify_gift_received": "🎁 Сделка #{code}: подарок получен гарантом.",
    "admin.notify_gift_sent": (
        "📦 Сделка #{code}: продавец сообщил, что отправил подарок гаранту. "
        "Проверьте аккаунт @{guarantor}."
    ),
    "admin.notify_ton_paid": (
        "💰 Сделка #{code}: автоматически подтверждена TON-оплата "
        "на {amount} TON."
    ),
    "admin.payout_title": (
        "💸 <b>Выплата продавцу</b>\n\n"
        "Сделка: <b>#{code}</b>\n"
        "Сумма: <b>{amount} {currency}</b>\n"
        "Способ: {method}\n\n"
        "Реквизиты продавца:\n{details}\n\n"
        "Переведите деньги продавцу, передайте подарок покупателю "
        "и нажмите «✅ Завершить сделку»."
    ),
    "admin.payout_missing": (
        "⚠️ У продавца не привязаны реквизиты для «{method}». "
        "Попросите продавца добавить их в разделе «💳 Реквизиты»."
    ),
    # Fallback
    "fallback.text": "🤔 Не понял. Воспользуйтесь меню ниже:",
    "fallback.stale": "Кнопка устарела. Откройте меню заново.",
}

EN: dict[str, str] = {
    "common.banned": "⛔️ Your account is blocked.",
    "common.error": "⚠️ Something went wrong. Please try again.",
    "common.not_found": "❌ Nothing found.",
    "common.no_access": "⛔️ Access denied.",
    "btn.back_menu": "↩️ Back to menu",
    "btn.main_menu": "🏠 Menu",
    "btn.wallet": "👛 Add / change wallet",
    "btn.new_deal": "📄 Create a deal",
    "btn.referral": "🔗 Referral link",
    "btn.language": "🌐 Change language",
    "btn.buyer": "🛒 I'm a buyer",
    "btn.seller": "📦 I'm a seller",
    "btn.bind_requisites": "💳 Add payment details",
    "btn.back_to_deal": "📄 Back to deal creation",
    "btn.create_deal": "✅ Create deal",
    "btn.edit_amount": "✏️ Change amount",
    "btn.cancel_deal": "❌ Cancel deal",
    "btn.open_deal": "📄 Open deal",
    "btn.share_invite": "📤 Send the link to the other party",
    "btn.payinfo": "💳 Payment details",
    "btn.send_money": "💸 Send money to the guarantor",
    "btn.send_gift": "📦 Send gift to the guarantor",
    "btn.open_guarantor_chat": "💬 Open chat with @{guarantor}",
    "btn.gift_sent": "✅ I've sent the gift",
    "btn.i_paid": "💸 I've paid",
    "btn.requisites": "💳 Payment details",
    "btn.admin_stats": "📊 Statistics",
    "btn.admin_guarantor": "🏦 Guarantor details",
    "btn.admin_find": "🔎 Find a deal",
    "btn.admin_gift": "📦 Gift received",
    "btn.admin_paid": "💰 Payment received",
    "btn.admin_complete": "✅ Complete deal",
    "btn.admin_cancel": "❌ Cancel deal",
    "btn.lang_ru": "🇷🇺 Русский",
    "btn.lang_en": "🇬🇧 English",
    "menu.text": (
        "<b>Telegram P2P Guarantee</b>\n\n"
        "Welcome to <b>{brand}</b> — a reliable P2P guarantor\n\n"
        "👋 Buy and sell anything safely! From Telegram gifts and NFTs to tokens "
        "and fiat — deals go smoothly and without risk.\n"
        "🔹 Convenient wallet management\n"
        "🔹 Referral system\n\n"
        "Choose a section below:"
    ),
    "lang.title": "🌐 <b>Language / Язык</b>\n\nChoose the interface language:",
    "lang.changed_ru": "✅ Язык изменён на русский.",
    "lang.changed_en": "✅ Language changed to English.",
    "wallet.title": (
        "👛 <b>Wallet</b>\n\nCurrent wallet:\n<code>{address}</code>\n\n"
        "Send a new TON address to change the wallet."
    ),
    "wallet.title_empty": (
        "👛 <b>Wallet</b>\n\nYou don't have a wallet yet.\n\n"
        "Send a TON address (e.g. <code>EQ...</code>):"
    ),
    "wallet.saved": "✅ Wallet saved:\n<code>{address}</code>",
    "wallet.invalid": "❌ Invalid TON address. It must start with EQ/UQ and be 48 characters long.",
    "req.title": "💳 <b>Payment details</b>\n\nChoose a payment method to add details:",
    "req.saved": "✅ Payment details for «{method}» saved.",
    "req.invalid_phone": "❌ Invalid phone number. Try again.",
    "req.invalid_card": "❌ Invalid card number. Enter 16–19 digits.",
    "req.invalid_username": "❌ Invalid username. Example: @username",
    "req.invalid_address": "❌ Invalid TON address. Example: EQ... (48 characters)",
    "req.invalid_bank": "❌ Enter the bank name (at least 2 characters).",
    "req.invalid_holder": "❌ Enter the cardholder name (at least 2 characters).",
    "req.prompt.ton_address": "💎 Enter a TON address to receive payment:",
    "req.prompt.sbp_phone": "📱 Enter a phone number for SBP (e.g. +7 900 000-00-00):",
    "req.prompt.sbp_bank": "🏦 Enter the bank name (e.g. Sberbank):",
    "req.prompt.card_number": "💳 Enter the card number (16–19 digits):",
    "req.prompt.card_holder": "👤 Enter the cardholder name:",
    "req.prompt.stars_username": "⭐️ Enter your Telegram username to receive Stars (e.g. @username):",
    "req.details.sbp": "📱 {phone}\n🏦 {bank}",
    "req.details.card": "💳 {number}\n👤 {holder}",
    "req.details.stars": "⭐️ @{username}",
    "req.details.ton": "💎 <code>{address}</code>",
    "method.ton": "💎 TON",
    "method.sbp_rf": "🏦 SBP (RUB)",
    "method.card_rf": "💳 RU card (RUB)",
    "method.card_ua": "💳 UA card (UAH)",
    "method.stars": "⭐️ STARS",
    "deal.role_title": "🤝 <b>Creating a deal</b>\n\nChoose your role in the deal:",
    "deal.gift_link_buyer": (
        "🎁 <b>Send a link to the gift you want to buy:</b>\n\n"
        "<b>Example:</b> https://t.me/nft/PlushPepe-1"
    ),
    "deal.gift_link_seller": (
        "🎁 <b>Send a link to the gift you want to sell:</b>\n\n"
        "<b>Example:</b> https://t.me/nft/PlushPepe-1"
    ),
    "deal.invalid_link": (
        "❌ That doesn't look like a gift link.\n\n"
        "Send a link like: https://t.me/nft/PlushPepe-1"
    ),
    "deal.method_title": "💱 <b>Choose the currency / payment method for this deal:</b>",
    "deal.requisites_missing": (
        "❌ You haven't added payment details for «{method}» yet!\n\n"
        "Add details for this currency first, then return to the deal creation."
    ),
    "deal.amount_prompt": "💰 Enter the deal amount in {currency}:\n\nFor example: 1500",
    "deal.invalid_amount": "❌ Invalid amount. Enter a number greater than zero, e.g. 1500 or 12.5",
    "deal.summary": (
        "📋 <b>Check the deal details</b>\n\n"
        "🎁 Gift: {gift}\n"
        "👤 Your role: {role}\n"
        "💱 Payment method: {method}\n"
        "💰 Amount: {amount} {currency}\n"
        "🏦 Fee: {fee} {currency}\n\n"
        "Everything correct?"
    ),
    "deal.created": (
        "✅ <b>Deal #{code} created!</b>\n\n"
        "Send the link below to the other party so they can join the deal:\n{link}"
    ),
    "deal.card_title": "📄 <b>Deal #{code}</b>",
    "deal.card_gift": '🎁 Gift: <a href="{url}">{slug}</a>',
    "deal.card_role": "👤 Your role: {role}",
    "deal.card_method": "💱 Payment method: {method}",
    "deal.card_amount": "💰 Amount: {amount} {currency}",
    "deal.card_fee": "🏦 Fee: {fee} {currency}",
    "deal.card_status": "📌 Status: {status}",
    "deal.card_guarantor": "🏦 Guarantor: @{guarantor}",
    "deal.gift_send_hint": (
        "📦 Send the gift to the guarantor account @{guarantor}. "
        "After that the buyer will be able to pay."
    ),
    "deal.payment_guarantor_note": (
        "ℹ️ The money goes to the guarantor @{guarantor}, not to the seller. "
        "The guarantor will pass it to the seller after receiving the gift."
    ),
    "deal.gift_send_title": (
        "📦 <b>Sending the gift to the guarantor</b>\n\n"
        "Deal: <b>#{code}</b>\n\n"
        "1. Open the chat with the guarantor @{guarantor}\n"
        "2. Send the gift to that account\n"
        "3. Put the deal code in the comment: <code>{code}</code>\n\n"
        "When done, press «✅ I've sent the gift» — the guarantor will "
        "verify it and enable payment for the buyer."
    ),
    "deal.gift_sent_ok": (
        "✅ Marked as sent. The guarantor will verify the gift."
    ),
    "deal.gift_wait_counterparty": (
        "⏳ The other party has not joined the deal yet. "
        "You can send the gift after that."
    ),
    "deal.gift_already_received": (
        "✅ The gift is already marked as received by the guarantor."
    ),
    "deal.notify_gift_marked": (
        "🎁 The seller handed the gift to the guarantor. Deal #{code}"
    ),
    "deal.card_buyer": "🛒 Buyer: {buyer}",
    "deal.card_seller": "📦 Seller: {seller}",
    "deal.card_no_participant": "—",
    "deal.invite_line": "\n\n🔗 <b>Link for the other party:</b>\n{link}",
    "deal.not_found": "❌ Deal not found or already deleted.",
    "deal.already_full": "❌ Both parties have already joined this deal.",
    "deal.joined": "✅ You joined deal #{code} as {role}.",
    "deal.notify_joined": "🔔 {role} joined deal #{code}: {who}",
    "deal.notify_status": "🔔 Deal #{code} status: {status}",
    "deal.cancelled": "❌ Deal #{code} cancelled.",
    "deal.not_participant": "⛔️ You are not a participant of this deal.",
    "deal.payment_wait_hint": (
        "ℹ️ Payment will appear here once the guarantor receives the gift from the seller."
    ),
    "deal.payment_hint": (
        "💸 Pay <b>{amount} {currency}</b> using the guarantor details "
        "and press «I've paid»."
    ),
    "deal.payment_check_hint": (
        "⏳ You marked the payment — the guarantor is verifying it."
    ),
    "deal.payment_info_title": (
        "💳 <b>Payment details</b>\n\n"
        "Deal: <b>#{code}</b>\n"
        "Amount: <b>{amount} {currency}</b>\n"
        "Method: {method}\n\n"
        "{details}\n\n"
        "ℹ️ The money goes to the guarantor @{guarantor}, not to the seller.\n\n"
        "After payment, return to the deal and press «I've paid»."
    ),
    "deal.payment_info_missing": (
        "⚠️ Guarantor details for «{method}» are not configured yet. "
        "Contact support."
    ),
    "deal.payment_claimed": "✅ Payment marked. The guarantor will verify it.",
    "deal.notify_buyer_paid": "✅ The buyer has paid for the item. Deal #{code}",
    "deal.payment_already_claimed": (
        "Payment is already marked, waiting for the guarantor to confirm."
    ),
    "deal.back_to_deal": "◀️ Back to deal",
    "role.buyer": "Buyer",
    "role.seller": "Seller",
    "status.waiting_counterparty": "⏳ Waiting for the other party",
    "status.waiting_gift": "🎁 Waiting for the gift",
    "status.gift_held": "🔒 Gift held by guarantor",
    "status.waiting_payment": "⏳ Verifying payment",
    "status.paid": "💰 Paid",
    "status.completed": "✅ Completed",
    "status.cancelled": "❌ Cancelled",
    "status.disputed": "⚠️ Dispute",
    "ref.title": (
        "🔗 <b>Referral link</b>\n\n"
        "Invite friends and get <b>{percent}%</b> of the fee from their deals.\n\n"
        "👥 Invited: <b>{count}</b>\n"
        "💰 Earned: <b>{earned}</b>\n\n"
        "Your link:\n<code>{link}</code>"
    ),
    "ref.applied": "🎉 Referral link applied!",
    "admin.title": (
        "🛠 <b>Admin panel</b>\n\n"
        "👥 Users: <b>{users}</b>\n"
        "📄 Deals total: <b>{deals}</b>\n"
        "🔥 Active: <b>{active}</b>"
    ),
    "admin.guarantor_title": (
        "🏦 <b>Guarantor details</b>\n\n"
        "Choose a payment method to set or change details:"
    ),
    "admin.guarantor_current": (
        "🏦 <b>Guarantor details: {method}</b>\n\n{details}\n\n"
        "Send new data to change."
    ),
    "admin.guarantor_saved": "✅ Guarantor details for «{method}» saved.",
    "admin.deal_prompt": "🔎 Enter the deal code:",
    "admin.deal_not_found": "❌ Deal not found.",
    "admin.action_done": "✅ Done.",
    "admin.no_access": "⛔️ Access denied.",
    "admin.notify_payment_claimed": (
        "✅ The buyer has paid for the item. Deal #{code} "
        "({amount} {currency}). Check the incoming payment."
    ),
    "admin.notify_gift_received": "🎁 Deal #{code}: gift received by the guarantor.",
    "admin.notify_gift_sent": (
        "📦 Deal #{code}: the seller says the gift was sent to the guarantor. "
        "Check the @{guarantor} account."
    ),
    "admin.notify_ton_paid": (
        "💰 Deal #{code}: TON payment of {amount} TON confirmed automatically."
    ),
    "admin.payout_title": (
        "💸 <b>Payout to the seller</b>\n\n"
        "Deal: <b>#{code}</b>\n"
        "Amount: <b>{amount} {currency}</b>\n"
        "Method: {method}\n\n"
        "Seller requisites:\n{details}\n\n"
        "Send the money to the seller, hand the gift to the buyer "
        "and press «✅ Complete deal»."
    ),
    "admin.payout_missing": (
        "⚠️ The seller has no requisites for «{method}». "
        "Ask the seller to add them in «💳 Payment details»."
    ),
    "fallback.text": "🤔 I didn't get that. Use the menu below:",
    "fallback.stale": "This button is outdated. Open the menu again.",
}

TEXTS: dict[str, dict[str, str]] = {"ru": RU, "en": EN}


class Translator:
    __slots__ = ("language",)

    def __init__(self, language: Language | str | None):
        try:
            self.language = Language(language) if language else Language.RU
        except ValueError:
            self.language = Language.RU

    def __call__(self, key: str, **kwargs) -> str:
        table = TEXTS.get(self.language.value, RU)
        template = table.get(key) or RU.get(key) or key
        if kwargs:
            try:
                return template.format(**kwargs)
            except (KeyError, IndexError):
                return template
        return template
