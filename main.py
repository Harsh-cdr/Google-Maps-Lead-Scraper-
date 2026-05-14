from playwright.sync_api import sync_playwright
import argparse
import random
import pandas as pd
import re


def scroll_feed(args,page):
    feed = page.locator("div[role='feed']")
    for _ in range(args.n):
        feed.evaluate(f"feed => feed.scrollBy(0,{random.randint(500,1000)})")
        page.wait_for_timeout(100)
    

def extract_mall_info(malls,args,page,data):
    
    for i, mall in enumerate(malls):
        
        
        mall_name = mall.locator("div.qBF1Pd").text_content()
        mall_star = float(mall.locator("span.MW4etd").text_content().strip())
        try:
            page.wait_for_selector("span.ZkP5Je", timeout=1500)
        except:
            page.wait_for_timeout(1500)
        try:
            mall_review_number = mall.locator("span.ZkP5Je").text_content(timeout=1500).split("(")[1].strip(")")
            
        except:
            mall_review_number = "N/A"
        
        mall.click()#"div[role='article']"
        try:
            page.wait_for_selector("span.ZDu9vd",timeout=1500)
        except:
            pass
        # page.wait_for_selector("span.ZDu9vd") or page.wait_for_timeout(2000)
        try:
            # page.wait_for_selector("button.CsEnBe", timeout=1500)
            mall_no = page.locator("button[aria-label*='Phone']").text_content(timeout=1500).strip("")
        except:
            mall_no = "N/A"

        try:
            # page.wait_for_selector("span.ZDu9vd", timeout=1500)
            text = page.locator("span.ZDu9vd").text_content(timeout=1500)
        except:
            text = "N/A·"
        
        
        if "Closes soon" in text:
            status = "Closes soon"
        elif "Open" in text and not "Opens" in text: 
            status = "Open"
        elif "Closed" in text:
            status = "Closed"
        else:
            status = text.split("·")[0].strip() 
            
        data.append({
            "Name":mall_name, 
            "Stars": mall_star,
            "Reviews": mall_review_number,
            "Status": status,
            "Contact Number": mall_no
        })
        
        if i +1  == int(args.n):
            break
    return data
    


def scrape_malls(args,data):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless= False)

        context = browser.new_context()
        page = context.new_page()
        page.goto("https://www.google.com/maps")
        
        page.locator("input.UGojuc").fill(args.s)
        page.locator("button[aria-label='Search']").click()
        page.wait_for_selector("div[role='article']")

        scroll_feed(args,page)
        malls = page.locator("div[role='article']").all()
        
        extract_mall_info(malls,args,page,data)
        
        context.close()
        browser.close()
    return data

def save_data(args,data):
    df = pd.DataFrame(data)
    df = df[df["Stars"] >= args.min_r]
    df.to_csv(f"{args.s}.csv",index= False)
    print(df)


def main():
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--s",type=  str,default="Malls in bangalore",help="Search query")
    parser.add_argument("--n",type=int, default=5, help="Number of malls to scrape")
    parser.add_argument("--min_r","--minimum_rating", type=float, default=0.0, help="Filter by minimum rating")
    args = parser.parse_args()
    data =[]
    data = scrape_malls(args,data)
    
    save_data(args,data)


if __name__ == "__main__":
    main()

