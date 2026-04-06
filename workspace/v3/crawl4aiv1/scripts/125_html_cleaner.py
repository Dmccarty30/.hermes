from bs4 import BeautifulSoup
import json

html_content = '''<table width="100%" border="0" cellspacing="0" cellpadding="5">
  <tbody><tr>
    <td>
<div id="pagecontent"><style type="text/css">.rightcolumn{ display:none}
</style>
</div><br>

<!-- module area -->

<div id="pagecolumnspot" dojotype="dojox.layout.ContentPane" style="z-index: -5; overflow: visible;" executescripts="true" class="dijitContentPane" widgetid="pagecolumnspot">

<script type="text/javascript">

	 function updatepagecolumn(updateurl){
			 dojo.style("pagecolumnspot", "opacity", "0");
			 var xhrArgs = {
			    url: updateurl,
				handleAs: "text",
                load: function(data) {
				dijit.byId("pagecolumnspot").attr('content', data);
				  dojo.fadeIn({
                    node: "pagecolumnspot",
					duration:400
				}).play();

                }
            };
            var deferred = dojo.xhrGet(xhrArgs);

			}

			function addpagemod(){
			 dojo.style("pagecolumnspot", "opacity", "0");
			 var xhrArgs = {
			    url: "page_column.cfm",
				form: "pagecoladdmodpage",
				handleAs: "text",
                load: function(data) {
                dijit.byId("pagecolumnspot").attr('content', data);
				  dojo.fadeIn({
                    node: "pagecolumnspot",
					duration:400
				}).play();

                }
            };
            var deferred = dojo.xhrPost(xhrArgs);

			}

</script>

                <table width="100%" border="0" cellpadding="0" cellspacing="0">

              </table>

         </div>

<!-- end module area -->

<div align="center">

            <div style="padding:0px; max-width:1400px">

<table border="0" cellspacing="0" cellpadding="2" width="100%" style="height:100%">
  <tbody><tr>
                  <td valign="bottom">

      <table width="100%" border="0" cellspacing="0" cellpadding="10" style="height:100%">

     <tbody><tr class="resprow">
            <td valign="top" class="respcell resp33" style="height:100%; overflow:hidden">

            <div style="padding:10px; height:auto; min-height:100%;" class="w3-card">

              <div class="headlinehometitle" style="padding-bottom:16px;padding-top:0px;position:relative;line-height:30px; display:table">

              <a href="https://www.wahkiakumpud.org/journeyman-lineman-m-f" title="Read Full Article"> Wahkiakum PUD -Journeyman Lineman - Local 77</a>
				</div>

              Position: JOURNEYMAN LINEMAN Salary: $64.55 hourly Duties: Perform electrical line work involved in the construction, operation and maintenance of overhead and underground electrical system facilities.

              </div>

            </td>

        <td valign="top" class="respcell resp33" style="height:100%; overflow:hidden">

            <div style="padding:10px; height:auto; min-height:100%;" class="w3-card">

              <div class="headlinehometitle" style="padding-bottom:16px;padding-top:0px;position:relative;line-height:30px; display:table">

              <a href="https://www.usajobs.gov/job/815266200" title="Read Full Article"> BPA Electrician</a>
				</div>

              Electrician/Maintenance
Closing Date 10/21/25

              </div>

            </td>

        <td valign="top" class="respcell resp33" style="height:100%; overflow:hidden">

            <div style="padding:10px; height:auto; min-height:100%;" class="w3-card">

              <div class="headlinehometitle" style="padding-bottom:16px;padding-top:0px;position:relative;line-height:30px; display:table">

              <a href="https://nwcpud.bamboohr.com/careers/25" title="Read Full Article" target="_blank"> Northern Wasco PUD - Journeyman Lineman</a>
				</div>

              Northern Wasco County People's Utility District (NWCPUD) in The Dalles, OR is searching for a Journeyman Lineman to join our team.
This position offers a $20,000 sign-on bonus and a Mon-Thurs 4/10 work schedule.

              </div>

            </td>

       </tr>
     <tr class="resprow">
            <td valign="top" class="respcell resp33" style="height:100%; overflow:hidden">

            <div style="padding:10px; height:auto; min-height:100%;" class="w3-card">

              <div class="headlinehometitle" style="padding-bottom:16px;padding-top:0px;position:relative;line-height:30px; display:table">

              <a href="?zone=/unionactive/view_article.cfm&amp;HomeID=922397&amp;page=Job20Listings" title="Read Full Article"> UTS Traffic Services - Flagger</a>
				</div>

              Job Description: Traffic Controller (Flagger)

Overview

Join our Team today! No Traffic Control experience necessary! We provide paid training and certifications!

              </div>

            </td>

        <td valign="top" class="respcell resp33" style="height:100%; overflow:hidden">

            <div style="padding:10px; height:auto; min-height:100%;" class="w3-card">

              <div class="headlinehometitle" style="padding-bottom:16px;padding-top:0px;position:relative;line-height:30px; display:table">

              <a href="https://www.westoregon.org/about/jobs/journeyman-lineman/" title="Read Full Article"> West Oregon Electric Coop. - Journeyman Lineman</a>
				</div>

              For more information please contact:
503-429-3021  Andy Larson
AndyL@WestOregon.Org

              </div>

            </td>

        <td valign="top" class="respcell resp33" style="height:100%; overflow:hidden">

            <div style="padding:10px; height:auto; min-height:100%;" class="w3-card">

              <div class="headlinehometitle" style="padding-bottom:16px;padding-top:0px;position:relative;line-height:30px; display:table">

              <a href="?zone=/unionactive/view_article.cfm&amp;HomeID=695941&amp;page=Job20Listings" title="Read Full Article"> United Traffic Control</a>
				</div>

              United Traffic Control is looking for flaggers.  If interested please call (360)673-9328.

              </div>

            </td>

       </tr>
     <tr class="resprow">
            <td valign="top" class="respcell resp33" style="height:100%; overflow:hidden">

            <div style="padding:10px; height:auto; min-height:100%;" class="w3-card">

              <div class="headlinehometitle" style="padding-bottom:16px;padding-top:0px;position:relative;line-height:30px; display:table">

              <a href="?zone=/unionactive/view_article.cfm&amp;HomeID=554064&amp;page=Job20Listings" title="Read Full Article"> Northwest Traffic Control </a>
				</div>

              Northwest Traffic Control is looking for flaggers.  If interested please call (503)262-6500

              </div>

            </td>

       </tr>
      </tbody></table>
                  </td>
                </tr>

            </tbody></table>

<br>
</div>
</div>

<br>

<br>

  <div align="center" class="pagedates">

Page Last Updated: Nov 19, 2024 (13:38:00)
         </div>
</td>
  </tr>
</tbody></table>'''

soup = BeautifulSoup(html_content, 'html.parser')

# Locate the main table
main_table = soup.find('table', {'cellpadding': '2', 'width': '100%'})

jobs = []

# Extract job listings
for row in main_table.find_all('tr', class_='resprow'):
    job = {}

    # Extract job title and link
    title_element = row.find('a')
    if title_element:
        job['title'] = title_element.text.strip()
        job['link'] = title_element['href']

    # Extract position and description
    description = row.find('div', class_='w3-card')
    if description:
        job['description'] = description.text.strip()

    if job:
        jobs.append(job)

# Save the data to a JSON file
with open('cleaned_jobs.json', 'w') as f:
    json.dump(jobs, f, indent=4)