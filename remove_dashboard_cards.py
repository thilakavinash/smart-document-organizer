path = r"frontend\src\routes\index.tsx"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

orig = content

avg_processing_block = """              <StatCard
                label="Avg Processing"
                value={`${(stats.processing_time ?? 0).toFixed(2)}s`}
                icon={Clock}
              />
"""

processing_trend_block = """      <Card>
        <CardHeader>
          <CardTitle>Processing Trend</CardTitle>
        </CardHeader>
        <CardContent className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={trend}>
              <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
              <XAxis dataKey="date" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip />
              <Line type="monotone" dataKey="value" stroke="#f59e0b" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>
"""

c1 = content.count(avg_processing_block)
c2 = content.count(processing_trend_block)
print("Avg Processing block found:", c1, "time(s)")
print("Processing Trend block found:", c2, "time(s)")

content = content.replace(avg_processing_block, "")
content = content.replace(processing_trend_block, "")

if content != orig:
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("File updated.")
else:
    print("No changes made.")
