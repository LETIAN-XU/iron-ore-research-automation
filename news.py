import re

def extract_entities(title):
    """提取标题中的关键实体（公司名+事件关键词+数字）"""
    companies = ['BHP', 'Rio', 'Tinto', 'Vale', 'FMG', 'NMDC', 'JSW', 'Anglo', 'Gold', 'Fortescue', 'First Quantum']
    events = ['ban', 'CEO', 'production', 'shares', 'iron', 'ore', 'mine', 'mining', 'deal', 'contract', 'forecast', 'output', 'export', 'price', 'tonnes', 'coal', 'copper', 'lithium', 'gold', 'exploration', 'export', 'strategy']
    entities = []
    title_lower = title.lower()
    for co in companies:
        if co.lower() in title_lower:
            entities.append(co)
    for ev in events:
        if ev in title_lower:
            entities.append(ev)
    numbers = re.findall('\\d+\\s*(?:million|billion|mt|mn|bn)', title_lower)
    entities.extend(numbers)
    return set(entities)

def compute_similarity(title1, title2):
    """计算两个标题的相似度 (0-1)"""
    ent1, ent2 = (extract_entities(title1), extract_entities(title2))
    if ent1 and ent2:
        intersection = len(ent1 & ent2)
        union = len(ent1 | ent2)
        entity_sim = intersection / union if union > 0 else 0
    else:
        entity_sim = 0
    stopwords = {'the', 'a', 'an', 'of', 'in', 'on', 'at', 'to', 'for', 'and', 'or', 'is', 'as', 'with', 'by', 'from', 'be', 'are', 'its', "'s", 's', 'first', 'new', 'us', 'china', 'indian'}

    def tokenize(t):
        words = re.findall('\\w+', t.lower())
        return set((w for w in words if w not in stopwords and len(w) > 2))
    set1, set2 = (tokenize(title1), tokenize(title2))
    if set1 and set2:
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        word_sim = intersection / union if union > 0 else 0
    else:
        word_sim = 0
    return 0.7 * entity_sim + 0.3 * word_sim

def deduplicate_news(news_list, threshold=0.5):
    """基于相似度去重，相同主题的新闻只保留最完整的一条"""
    if not news_list:
        return []
    groups = []
    for news in news_list:
        best_match = None
        best_sim = 0
        for i, (rep, _) in enumerate(groups):
            sim = compute_similarity(news['title'], rep['title'])
            if sim >= threshold and sim > best_sim:
                best_sim = sim
                best_match = i
        if best_match is not None:
            groups[best_match][1].append(news)
            if len(news.get('content', '')) > len(groups[best_match][0].get('content', '')):
                groups[best_match] = (news, groups[best_match][1])
        else:
            groups.append((news, [news]))
    deduplicated = []
    for rep, similar in groups:
        dup_count = len(similar) - 1
        if dup_count > 0:
            rep['_dup_count'] = dup_count
        deduplicated.append(rep)
    removed = len(news_list) - len(deduplicated)
    if removed > 0:
        print(f'去重完成：移除 {removed} 条重复新闻，保留 {len(deduplicated)} 条')
    return deduplicated
